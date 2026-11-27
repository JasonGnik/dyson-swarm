"""R2 wireless comparators and environmental screens."""
import math
from ledger import AU,LIGHT,SIG,Q_
from links import factors,FCC

def compare(a,d,p):
    doc="beaming/out/beaming.json"
    a.context("beaming",doc,"beaming/params.yaml","https://ntrs.nasa.gov/api/citations/20090012238/downloads/20090012238.pdf")
    ideal,guard=factors(p)
    modes=d["spectrum"]
    tests=[("ideal tau",modes["ideal_tau"],ideal*math.pi/4),("guarded tau",modes["guarded_tau"],guard*math.pi/4)]
    for row in modes["rows"]:
        for x in row["aperture_product"]:
            scale=row["wavelength_m"]*AU*x["distance_AU"]
            tests.extend([(row["mode"]+" ideal",x["ideal_m2"],ideal*scale),(row["mode"]+" guarded",x["guarded_m2"],guard*scale)])
        tests.append((row["mode"]+" DC fraction",row["conditioned_dc_over_tx_dc"],row["dc_to_launched"]*p["link"]["capture"]*row["aperture_intercept_to_dc"]*p["link"]["bus_eff"]))
    a.pairs("Candidate link apertures and DC efficiency",tests,"Airy encircled energy, guarded product and Goubau parameter for each wavelength and separation.")
    route=d["versioned_routes"]["historical_200MHz"]
    tests=[]
    for row in route["rows"]:
        for x in row["apertures"]:
            scale=LIGHT/200e6*row["axial_path_AU"]*AU/x["column_diameter_m"]
            tests.extend([("ideal m",x["ideal_tx_m"],ideal*scale),("guarded m",x["guarded_tx_m"],guard*scale)])
    a.pairs("200 MHz research-column aperture",tests,"Check the historical research option at its stated axial range. Its receiver has zero firm allocation.")
    wave=p["round2"]["regional"]["wavelength_m"]
    tests=[]
    for x in d["regional"]:
        peak=x["launch_W"]*x["emitting_area_m2"]/(wave*1000*x["range_km"])**2
        tests.extend([("nominal W/m²",x["worst_single_W_m2"],peak),("two-source conservative W/m²",x["worst_two_coherent_W_m2"],4*peak),
                      ("open skin K",x["open_circuit_skin_max_K"],(120**4+(5+peak)/(.112*SIG))**.25),
                      ("intercept W",x["launch_W"]-x["uncredited_W"],x["absolute_capture"]*x["launch_W"])])
    a.pairs("Regional irradiance and open-circuit temperatures",tests,"Compare aperture-bound flux with the published receiver input, open-circuit radiation and credited capture.")
    a.context("beaming",doc,FCC)
    earth=d["destinations"]["Earth"]
    flux=earth["aggregate_trial_max_W_m2"]
    mpe=Q_(1,"mW/cm^2").to("W/m^2").m
    a.check("Earth illustrative exposure screen",flux<=mpe,"Compare the aggregate design envelope with continuous general-public 2.45 GHz reference. A site-specific exposure map is still required.",dict(aggregate_W_m2=flux,public_reference_W_m2=mpe,qualified_W=earth["qualified_earth_export_W"]))
    a.pairs("Terrestrial end-to-end DC",[
        ("received RF W",earth["mean_RF_at_ground_W"],earth["ground_mean_W_m2"]*earth["ground_area_m2"]),
        ("minimum source W",earth["minimum_GEO_DC_W"],earth["mean_RF_at_ground_W"]/(earth["assumed_atmosphere"]*earth["assumed_capture"]*earth["assumed_RF_source_eff"]))],
        "Reconstruct the conversion and path losses from the received RF surface integral.")
