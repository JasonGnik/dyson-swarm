"""Adversarial checks across interfaces, independent of assertions made by producers."""
import math
from ledger import AU,C,LIGHT,YEAR

def beam_peak(launched,diameter,distance,wavelength,core,broadening):
    # Peak of the normalized, uniformly filled circular pupil. Broadening conserves core energy.
    return core*launched*math.pi*(diameter/2)**2/(wavelength*distance*broadening)**2

def evaluate(a):
    net="beaming/out/beaming.json"
    term="beaming/out/transmitter_spec.json"
    bp="beaming/params.yaml"
    el="collector/out/element.json"
    arch="architecture/out/architecture.json"
    moon="moon/out/moon.json"
    mer="mercury/out/mercury.json"
    log="logistics/out/logistics.json"
    d,t,p,c,ar,mo,m,l=map(a.read,[net,term,bp,el,arch,moon,mer,log])
    # Stress only the published, unmodified profile. Unspecified independent diffuse illumination
    # or active shaping would require a different model and supporting validation.
    a.context("beaming",net,term,bp,"beaming/calcs/physics.py")
    for r in d["links"]:
        label=r["destination"]
        core=p["link"]["usable_core"]
        broad=p["link"]["spot_broadening"]
        per_head=r["source_launched_W"]/r["simultaneous_independent_optical_links"]
        peak=beam_peak(per_head,t["aperture_m"],r["geometry"]["design_range_AU"]*AU,t["wavelength_m"],core,broad)
        rx=r["optical_receiver"]
        a.check(label+" single optical core peak",peak<=rx["assumed_cap_W_m2"],
                "At least one head carries the mean per-head power. Its unshaped broadened Airy core alone must fit the tile limit, even with all other footprints disjoint.",
                dict(core_peak_W_m2=peak,assumed_limit_W_m2=rx["assumed_cap_W_m2"]),
                "Validate the physical illumination pattern and local heat rejection at the priced operating point, then update the service rating.")
        if "gateway" in r:
            gw=r["gateway"]
            rx=r["surface_or_station_receiver"]
            trans=p["network"]["earth_atmospheric_transmission_trial"] if label=="earth" else 1.
            peak=beam_peak(gw["launched_rf_W"]*trans,gw["aperture_diameter_m"],r["final_hop_m"],LIGHT/2.45e9,core,broad)
            a.check(label+" RF core peak",peak<=rx["assumed_cap_W_m2"],
                    "Independent center irradiance of the published focused core. A larger receiver face reduces its face-average irradiance while the central spot retains its peak.",
                    dict(core_peak_W_m2=peak,assumed_limit_W_m2=rx["assumed_cap_W_m2"]),
                    "Re-evaluate the receiver rating using the spatial illumination and tile temperature under the actual profile.")
    demand=mo["operating_demand_W"]["lit_peak_with_recharge"]
    for owner,ref,rated in [("beaming",net,next(r["requested_net_load_W"] for r in d["links"] if r["destination"]=="moon")),
                            ("architecture",arch,ar["scheduled_service"]["routes"]["Moon"]["net_DC_W_per_block"])]:
        a.context(owner,ref,moon)
        a.pairs("Lunar user peak demand",[("one-block peak W",rated,demand)],
                "The power-service interface uses installed PV generation as the user load. The demand ledger separately includes processing, hotel and recharge.",
                "Use the lunar operating-demand and phase fields, and label any deliberate generation-replacement scenario.")
    a.context("mercury",mer,"mercury/params.yaml",el,term)
    rec=m["collector_and_transfer_recipe_per_kg_installed_before_losses"]
    fraction=a.read("mercury/params.yaml")["delivery"]["landed_fraction"]
    per_attempt=c["mass_kg"]*(rec["factory_electric_MJ"]+rec["freight_electric_MJ"]+m["transfer"]["sep_electric_MJ_per_kg_kit"])*1e6
    per_accepted=per_attempt/fraction
    rated=t["launched_W"]*c["transmitter_count"]
    emitted=rated*c["lifetime_yr"]*YEAR
    a.check("Lifetime exported-energy payback",emitted>=per_accepted,"Upper bound with 100% uptime at aperture nameplate, perfect user capture, and five commissioned years. The industrial energy return must include the positioning tug.",
            dict(build_and_transport_GWh=per_accepted/3.6e12,max_lifetime_export_GWh=emitted/3.6e12,
                 maximum_return_ratio=emitted/per_accepted,minimum_break_even_years=per_accepted/rated/YEAR),
            "Publish payback at the user boundary alongside gross-cell payback. Reconcile transport energy and qualified service life.")
    a.context("architecture",arch,el,mer,"architecture/out/service_host.json")
    n=ar["scheduled_service"]["collector_population_approx"]
    ore=n*c["mass_kg"]*rec["ore_kg"]
    a.row("KNOWN_LIMIT" if ore>m["material_inventory"]["planning_accessible_ore_kg"] else "PASS","Exterior belt first-fill ore",
          "All collectors succeed on first attempt. Hosts, repairs, and further manufacturing capacity are excluded. Compare single-pass common ore feed with the site inventory.",
          dict(collector_count=n,first_fill_feed_kg=ore,feed_over_Mercury_mass=ore/C.mercury_mass.to("kg").m,
               site_inventory_kg=m["material_inventory"]["planning_accessible_ore_kg"]))
    a.context("logistics",log,mer,el)
    imports=rec["import_kg"]
    collector_only=sum(v for k,v in imports.items() if k not in {"transfer_propellant","tug_hardware"})
    declared=l["nonlocal_collector_mass_fraction_for_import_screen"]
    tug=imports["tug_hardware"]
    if math.isclose(declared,collector_only+tug) and tug>0:
        a.row("WARN","Published collector import fraction","The named collector fraction also counts imported tug hardware. It is valid as freight per installed collector mass.",
              dict(published=declared,collector_only=collector_only,tug_hardware_per_collector_kg=tug),
              "Expose the two mass ratios separately and retain their sum for freight accounting.")
    host=a.read("architecture/out/service_host.json")["wet_mass_kg"]
    booked=l["mercury_to_ring"]["ring_useful_t"]*1000
    a.row("KNOWN_LIMIT","First service-host freight","The ring manifest budgets the collector. The architecture pilot also allocates one independent service host per source and assumes a separate supply boundary.",
          dict(booked_collector_kg=booked,host_kg=host,pair_kg=host+c["mass_kg"]))
