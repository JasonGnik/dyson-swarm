"""Comparable accepted-load energy and imported mass ledgers."""
from math import ceil, pi, asin, sqrt, exp
from hardware import service, ion,total
from inner_lane import electric

F9_CHEM=549.054/3.5*43/3600 # tonnes * GJ/t -> GWh; upper bound treating gross as propellant
F9_INPUT=F9_CHEM*1.25+.18 # processing/launch operations and allocated vehicle hardware (assumptions)
FH_INPUT=3*F9_INPUT
SHIP_CHEM=5250/4.6*50/3600
SHIP_INPUT=SHIP_CHEM*1.25+.60
def replacements(c,h,b,life):
    g=sum(x['mass_kg']*((life-1)//x.get('exchange_interval_yr',20)) for x in c['parts'])
    host=sum(x['total_kg']*((life-1)//x['replacement_yr']) for x in h['parts'])
    return g+host+b*((life-1)//10)
def budget(mass,launch,transfer,kw,life,cruise,attempt=.95):
    fabrication=mass*400/3.6e6
    gross=(launch+transfer+fabrication)/attempt
    user=kw*8766*life/1e6
    return dict(useful_load_kW=kw,lifetime_useful_GWh=user,launch_input_GWh=launch,fabrication_GWh=fabrication,
        transfer_input_GWh=transfer,loss_recovery_GWh=gross-(launch+transfer+fabrication),expected_total_input_GWh=gross,
        net_useful_less_input_GWh=user-gross,first_positive_years_from_dispatch=cruise+gross/(kw*8766/1e6) if gross<user else None,
        required_payback_after_arrival_yr=gross/(kw*8766/1e6),Earth_import_kg=mass/attempt,
        imported_kg_per_commissioned_average_kW=mass/attempt/kw,service_life_yr=life)
def demo(c,h,beam,pack,p):
    b=beam['feeder_installed_kg'];own=c['mass_kg']+h['mass_kg']+b+total(service)
    rad=6378+p['leo_altitude_km'];vc=sqrt(398600.4355/rad);period=2*pi*rad/vc
    lit=1-asin(6378/rad)/pi
    watts=c['P_wired_bus_W']*c['orbit_radius_AU']**2/c.get('operating_point',{}).get('cosine',1)*.92
    # Independent lower of ARCH’s thermally accepted day load and scaled COL output.
    lit_kw=min(100,(watts-1500)*.95/1000)
    kw=lit_kw*lit*.95
    ecl=period*(1-lit)/3600
    drag=.5*p['leo_drag_density_kg_m3']*(vc*1000)**2*2.2*p['leo_projected_area_m2']
    records=[]
    for life in [5,10,20]:
        sp=replacements(c,h,b,life)+36*((life-1)//3)
        # 0.32 km/s disposal and 60 m/s commissioning, Xe 30 km/s. Ion head, gas shell and processor added.
        inert=own+sp+78+36; gas=inert*(exp(.38/30)-1)+drag*life*31557600/30000
        mass=inert+gas+pack
        rec=budget(mass,F9_INPUT,0,kw,life,0)
        records.append(dict(**rec,packed_kg=mass,spares_kg=sp,extra_gas_kg=gas,delivery_probability=.95))
    return dict(records=records,lit_fraction=lit,orbital_period_s=period,eclipse_hours=ecl,eclipse_energy_Wh=ecl*(420+1500),
        daylight_compute_kW=lit_kw,drag_N=drag,available_battery_Wh=h['usable_battery_Wh']+36*120*.70,altitude_km=p['leo_altitude_km'],
        conditional_price_USD=74000000,provider_price_scope='2026 standard payment plan; excludes payload and special orbit',
        handoff='one launch, co-manifest, separation in target orbit, deploy each rack, close isolated feeder, run/measure daylight job then restart after eclipse',
        cadence_growth='one article; zero annual additions after first; full retirement at service life')
def lane(c,h,beam,pack,year,origin,life=10,years=2.5,boosted=False):
    b=beam['feeder_installed_kg']
    sp=replacements(c,h,b,life)
    packed=c['mass_kg']+h['mass_kg']+b+total(service)+total(ion)+sp+pack
    # Keep the emptied packing racks attached, price every kg during insertion.
    tr=electric(origin,year,c['orbit_radius_AU'],years,packed,39.2266,.65,boosted)
    gas=tr['flight_gas_kg'];wet=packed+gas
    solar_W=c['P_wired_bus_W']*c['orbit_radius_AU']**2/c.get('operating_point',{}).get('cosine',1)
    available=min(14*6.8,c['P_wired_bus_W']/1000*.92)
    rad_kW=5*6*2*.86*5.670374419e-8*(370**4-250**4)*.85/1000 # one of six radiator leaves out
    constraints={'cluster_one_head_out':tr['peak_thruster_kW']<available,
       'solar_power_1AU_equivalent':tr['peak_at_1AU_equivalent_kW']+2<solar_W/1000*.92,
       'Xe_capacity':gas<2000,'life_head':gas/14<918 and years*8766<51200,
       'navigation_1km':tr['propagated_position_error_km']<1 and tr['velocity_error_ms']<.01,
       'heat_margin':tr['peak_thruster_kW']*.35+2<rad_kW,'finite_life':years<7.23,
       'Cruise_PV_peak_flux':tr['minimum_solar_distance_AU']>=.64 if origin=='earth' else False}
    n=ceil(1000/c['mass_kg'])
    # Two indivisible generators share one departure, each with its own co-located host.
    capacity=16800 # marketed Mars capacity; flight-specific Earth-departure confirmation is open
    constraints['launch_mass_proxy']=n*wet<capacity if origin=='earth' else True
    kw=min(h['load_design_W'],c['P_named_load_W'])/1000*.95
    rec=budget(n*wet,FH_INPUT if origin=='earth' else 0,n*tr['electric_MWh']/1000,kw*n,life,years)
    norm=n*c['mass_kg']/1000
    return dict(**rec,origin=origin,year=year,stacks=n,generator_installed_t=norm,incremental_host_each_kg=h['mass_kg'],
          feeder_each_kg=b,spares_each_kg=sp,package_each_kg=pack,dispatch_each_kg=wet,transfer=tr,checks=constraints,
          cold_rejection_one_leaf_out_kW=rad_kW,outermost_supply_kW=solar_W/1000,
          gross_departure_kg_per_generator_kg=n*wet/(norm*1000),transfer_GWh_per_installed_t=n*tr['electric_MWh']/1000/norm,
          launch_input_GWh_per_installed_t=rec['launch_input_GWh']/norm,loss_recovery_GWh_per_installed_t=rec['loss_recovery_GWh']/norm,
          delivered_by_model=all(constraints.values()),accepted_flight_kg=0,
          caveat='Mercury departure input and port excluded here; compare complete surface chain separately' if origin=='mercury' else 'FH bid, exact C3 injection, hot-array and assembled transfer acceptance remain qualification gates')
