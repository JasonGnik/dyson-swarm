"""Diffraction, power and thermal checks on published space power service links."""
import math
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import j1
from ledger import AU, LIGHT, Q_, SIG

FCC="https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-1/subpart-I/section-1.1310"
def airy(x):
    # Numerical integral of normalized circular-pupil irradiance over a disk.
    return quad(lambda u:2*j1(u)**2/u if u else 0,0,x,epsabs=1e-12)[0]
def factors(p):
    link=p["link"]
    def factor(x):
        return 2/math.pi*brentq(lambda z:airy(z)-x,0,35)
    return (factor(link["capture"]),factor(link["capture"]/link["usable_core"])*
            link["spot_broadening"]/(1-p["terminal"]["max_centroid_offset_over_receiver_radius"]))

def evaluate(a):
    doc="beaming/out/beaming.json"
    par="beaming/params.yaml"
    term="beaming/out/transmitter_spec.json"
    a.context("beaming",doc,par,term,"https://ntrs.nasa.gov/api/citations/20090012238/downloads/20090012238.pdf")
    d,p,t=map(a.read,[doc,par,term])
    ideal,guard=factors(p)
    cap=p["link"]["capture"]
    modes=d["modes"]
    tests=[("ideal",modes["ideal_product_over_lambda_L"],ideal),("guarded",modes["guarded_product_over_lambda_L"],guard)]
    for row in modes["rows"]:
        for x in row["aperture_product"]:
            k=row["mode"]+" "+str(x["distance_AU"])
            product=row["wavelength_m"]*x["distance_AU"]*AU
            tests.extend([(k+" ideal",x["ideal_m2"],ideal*product),(k+" guarded",x["guarded_m2"],guard*product)])
        tests.append((row["mode"]+" end/end",row["conditioned_dc_over_tx_dc"],
                    row["dc_to_launched"]*cap*row["aperture_intercept_to_dc"]*p["link"]["bus_eff"]))
    tests.extend([("ideal tau",modes["ideal_tau"],ideal*math.pi/4),("guarded tau",modes["guarded_tau"],guard*math.pi/4)])
    a.pairs("Mode and distance sweep",tests,"Integrated Airy disk with core, offset and broadening allowances. Goubau parameter τ = √(At Ar)/(λL) for circular apertures.")
    for row in d["links"]:
        name=row["destination"]
        opt=row["optical_receiver"]
        path=row["geometry"]["design_range_AU"]*AU
        source=row["source_DC_W"]
        P=source*t["dc_to_beam_efficiency"]*cap
        tests=[("optical receiver diameter m",opt["minimum_diffraction_disk_diameter_m"],guard*t["wavelength_m"]*path/t["aperture_m"])]
        receivers=[opt]
        last=row.get("surface_or_station_receiver")
        if last:
            receivers.append(last)
            tests.append(("RF receiver diameter m",last["minimum_diffraction_disk_diameter_m"],
                          guard*(LIGHT/2.45e9)*row["final_hop_m"]/row["gateway"]["aperture_diameter_m"]))
        for rx in receivers:
            kind=rx["type"]
            area=rx["projected_square_side_m"]**2
            eta=rx["mean_conversion_efficiency"]*p["receivers"]["bus_efficiency"]
            mean=P/area
            out=P*eta-rx["housekeeping_W"]
            external=rx["environment_heat_W"]/area
            _,peak,idle,_,sink,eps,limit,mount=p["receivers"]["kinds"][kind]
            maximum=mean*p["receivers"]["peak_over_face_mean"]
            hot_heat=maximum*(1-eta)+idle+external
            if mount=="space":
                low=p["low_flux"]
                eps=max(low["fixed_front_emissivity_view_space"]+low["regulated_back_emit_view_min"],
                        min(eps+low["fixed_front_emissivity_view_space"],
                        hot_heat/(SIG*(rx["thermal_hold_setpoint_K"]**4-sink**4))))
            hot=(sink**4+hot_heat/(SIG*eps))**.25
            avg=(sink**4+((P-out)/area+external)/(SIG*rx["model_effective_emissivity_view"]))**.25
            tests.extend([(kind+" incident W",rx["incident_W"],P),(kind+" mean W/m²",rx["mean_flux_W_m2"],mean),
                          (kind+" peak W/m²",rx["envelope_peak_W_m2"],maximum),
                          (kind+" hot K",rx["equilibrium_hot_skin_K"],hot),(kind+" mean K",rx["equilibrium_mean_skin_K"],avg),
                          (kind+" net W",rx["required_output_W"],out)])
            a.check(name+" "+kind+" operating envelope",0<=eta<=1 and hot<=limit and maximum<=peak*(1+1e-10),
                    "Calculated peak and hot skin compared with the receiver's design limits.",
                    dict(peak_W_m2=maximum,assumed_cap_W_m2=peak,hot_K=hot,limit_K=limit))
            if rx is opt and last:
                trans=p["network"]["earth_atmospheric_transmission_trial"] if name=="earth" else 1
                P=out*p["gateway"]["dc_to_rf"]*trans*cap
        tests.extend([("efficiency",row["useful_DC_over_source_DC"],out/source),
                      ("load W",row["requested_net_load_W"],out),("loss closure W",source,out+sum(row["losses"].values()))])
        a.pairs(name+" link budget",tests,"Transmit, capture, conversion, standby and each relay are applied in sequence.")
    earth=next(row["surface_or_station_receiver"] for row in d["links"] if row["destination"]=="earth")
    a.context("beaming",doc,par,FCC)
    limit=Q_(1,"mW/cm^2").to("W/m^2").m
    peak=earth["envelope_peak_W_m2"]
    a.check("Earth public exposure reference",peak<=min(limit,p["network"]["trial_surface_earth_peak_W_m2"]),
            "2.45 GHz public MPE, assuming continuous exposure to modeled peak. Single-link face screen.",
            dict(receiver_peak_W_m2=peak,US_public_MPE_W_m2=limit,project_peak_W_m2=p["network"]["trial_surface_earth_peak_W_m2"]))
    a.row("KNOWN_LIMIT","Earth service qualification","Exposure outside the receiving site, coincident beams, transient faults, aircraft and aggregate background lack a validated spatial/time exposure map.",
          {"firm_Earth_W":next(r["committed_firm_W"] for r in d["links"] if r["destination"]=="earth")})
    a.context("beaming",doc,"../params.yaml","../v3/out/lift_compare.json")
    driver=d["rf_driver"]
    tests=[("frequency Hz",driver["frequency_Hz"],a.read("../params.yaml")["rf_lift"]["frequency_Hz"])]
    wave=LIGHT/driver["frequency_Hz"]
    for row in driver["rows"]:
        path=row["source_radius_AU"]*AU-driver["shell_radius_m"]
        for x in row["apertures"]:
            for k,f in [("ideal_tx_m",ideal),("guarded_tx_m",guard)]:
                tests.append((f"{row['source_radius_AU']} AU {x['column_diameter_m']} m {k}",x[k],f*wave*path/x["column_diameter_m"]))
    a.pairs("Coronal research aperture",tests,"200 MHz conditional solar research case on the finite source-to-shell distance.")
