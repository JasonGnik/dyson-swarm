"""Run D. SI throughout. Symmetric finite-slew dispatch and common-mass orbit control."""
from bisect import bisect_right
from math import ceil, cos, exp, expm1, pi, radians, sqrt, prod
import numpy as np
import ladder as l
from future import EX, save

T = 1.19*l.MYR
RAMP = 20*l.YR
U = 900_000.0                           # asymptotic speed relative to source, m/s
CONE = 8.
UAX = U*cos(radians(CONE))
TIMES = np.array([0., RAMP, T/2-RAMP, T/2, T/2+RAMP, T-RAMP, T])
LEVEL = np.array([0.,1.,1.,0.,-1.,-1.,0.])
G = l.GM/l.M
AXIS = np.array(l.read(l.EXPORT/'caplan_design.json')['control']['first_leg_Sun_unit_vector'])
NAMES = 'Mercury Venus EMB Mars Jupiter Saturn Uranus Neptune'.split()
GM = np.array([22031.868551,324858.592,403503.235625,42828.375816,126712764.1,37940584.8418,5794556.4,6836527.100580])*1e9
RADII = np.array([2439.7,6051.8,6371.,3389.5,69911.,58232.,25362.,24622.])*1e3
ORBIT = np.array([.3871,.7233,1.0000,1.5237,5.2029,9.5367,19.1892,30.0699])*l.AU
ECC = np.array([.20564,.00678,.01671,.09339,.04839,.05386,.04726,.00859])
CHAIN = dict(concentrated_sun_to_DC=.78, DC_to_light=.94, optical_delivery=.97, received_to_escape_work=.90)
ION = l.read(l.BASE/'exports/caplan_design.json')['outflow_working']['escape']['ionization_J_kg']
NAT = l.L/l.C**2+l.ref.WIND


def integrals(t, levels):
    """Integrate a linear event history, including the displacement moment."""
    impulse = distance = 0.
    for start,stop,f,g in zip(TIMES,TIMES[1:],levels,levels[1:]):
        dt = np.clip(t-start,0,stop-start)
        slope = (g-f)/(stop-start)
        distance += impulse*dt+f*dt**2/2+slope*dt**3/6
        impulse += f*dt+slope*dt**2/2
    return float(impulse),float(distance)


A = l.D/integrals(T,LEVEL)[1]
DV = A*integrals(T,abs(LEVEL))[0]
FINAL = exp(-DV/UAX)
# Native terrestrial masses stay fixed. Giant systems and the Sun shed the
# same fractional mass. The reference is the untouched Solar System.
M0 = GM/G
MASSES = M0.copy()
SUN0 = l.M
ORBIT_E_BOUND=np.array([.32,.08,.075,.16,.085,.10,.09,.05])
LOW=ORBIT*(1-ORBIT_E_BOUND)
HIGH=ORBIT*(1+ORBIT_E_BOUND)
REFLEX_M=np.dot(M0[:4],HIGH[:4]+.02*l.AU)/SUN0*(1/FINAL-1)
ALPHA = A/UAX
NATIVE = np.r_[SUN0,MASSES]
PLANET_CANT = 30.
PLANET_SPEED = UAX/cos(radians(PLANET_CANT))
TRIM_FLUX = 4e9


def state(t):
    """a(t), retained mass fraction x, orbital scale k, and its SI derivatives."""
    j = min(max(bisect_right(TIMES,t)-1,0),len(TIMES)-2)
    dt = TIMES[j+1]-TIMES[j]
    sign = float(np.interp(t,TIMES,LEVEL))
    x = exp(-ALPHA*integrals(t,abs(LEVEL))[0])
    slope = (abs(LEVEL[j+1])-abs(LEVEL[j]))/dt if 0<=t<T else 0.
    k = x**(1/3)
    kd = -k*ALPHA*abs(sign)/3
    kdd = k*((ALPHA*sign/3)**2-ALPHA*slope/3)
    return A*sign,x,k,kd,kdd


def rating(i):
    """Bound 2 k' v + k'' r at any orbital phase. Envelope on prepared twin."""
    peri = LOW[i]
    apo = HIGH[i]
    vmax = sqrt(1.02*l.GM*(1+ORBIT_E_BOUND[i])/peri)+100.  # secular/solar reflex allowance
    # Differential 1PN at equal coordinate time scales as k^2 relative to Newtonian.
    gr = (1-FINAL**(2/3))*10*(l.GM/peri**2)*(l.GM/peri)/l.C**2
    harmonic = 2*ALPHA*vmax/3+apo*(ALPHA/RAMP/3+(ALPHA/3)**2)
    # Center-of-mass shift of the Sun absorbs the short-period terrestrial
    # reflex. A 2GM/r^3 Lipschitz bound charges the remaining solar force;
    # the other terms are the four unshed rock-system monopoles.
    extra=2*l.GM*REFLEX_M/(peri-REFLEX_M)**3
    for j in range(4):
        if i!=j:
            separation=max(LOW[i]-HIGH[j],LOW[j]-HIGH[i])
            extra+=G*M0[j]*(1/FINAL-1)/(FINAL**(2/3)*separation**2)
    return harmonic,gr,extra


def satellite_controls(planets):
    # JPL satellite GM (km^3/s^2), rounded. Large satellites are part of each
    # parent's DE system GM. Inventory and common main force are already in it.
    rows={}
    for parent,group in {
        'EMB':{'Moon':4902.8001},
        'Jupiter':{'Io':5959.9,'Europa':3202.7,'Ganymede':9887.8,'Callisto':7179.3},
        'Saturn':{'Mimas':2.50,'Enceladus':7.21,'Tethys':41.21,'Dione':73.11,'Rhea':153.94,'Titan':8978.1,'Iapetus':120.50},
        'Uranus':{'Miranda':4.3,'Ariel':83.5,'Umbriel':85.1,'Titania':226.9,'Oberon':205.3},
        'Neptune':{'Triton':1428.5}}.items():
        for name,gm in group.items():
            m=gm*1e9/G
            acc=2.5*planets[parent]['photon_trim_rating_m_s2']+12*A
            rows[name]=dict(parent=parent,mass_kg=m,common_force_N=m*A,
                add_trim_m_s2=acc,additional_received_W=m*acc*l.C,
                consumable_kg=0. if name=='Moon' else m*(1-FINAL))
    distances=dict(Moon=384.4,Io=421.8,Europa=671.1,Ganymede=1070.4,Callisto=1882.7,
        Mimas=185.5,Enceladus=238.,Tethys=294.7,Dione=377.4,Rhea=527.1,Titan=1221.9,Iapetus=3560.8,
        Miranda=129.4,Ariel=190.9,Umbriel=266.,Titania=436.3,Oberon=583.5,Triton=354.8)
    for name,v in rows.items():
        par=planets[v['parent']]
        r=distances[name]*1e6
        rings=np.array(par['ring_radii_m'])
        # +/-8% moon orbital radius, +/-6% ring orbital radius and a service
        # clearance. Charge both redistributed host monopole and actual ring pull.
        gap=np.maximum(.92*r-1.06*rings,.94*rings-1.08*r)
        if min(gap)<=0: raise ValueError('Moon intersects ring reservation: '+name)
        dm=np.array(par['ring_mass_kg'])
        field=G*sum(dm*(1/gap**2+1/(.92*r)**2))
        v['ring_clearance_m']=min(gap)
        v['bounding_ring_field_m_s2']=field
        v['additional_received_W']=v['mass_kg']*l.C*(v['add_trim_m_s2']+field)
    return rows


def engineering():
    tr = A*SUN0
    mdot = tr/UAX
    eta = prod(CHAIN.values())
    # The photon tugs return their net counterimpulse to the solar relay system.
    # The charged terminal speed includes the rocky bodies carried by solar recoil.
    sun_speed=U*(1+sum(MASSES[:4])/(FINAL*(SUN0-NAT*T)))
    work = mdot*(l.B+ION+sun_speed**2/2)
    # Sun term in x(t) M_free(t); its radiation and wind stay in the natural ledger.
    year_grid = np.unique(np.r_[TIMES,np.linspace(0,T,2049)])
    natural = NAT*np.trapezoid([state(t)[1] for t in year_grid],year_grid)
    solar_spent = SUN0-(SUN0-NAT*T)*FINAL-natural
    planets = {}
    # Banks are rated at the initial mass. Both poles can be prepared before reversal.
    for i,name in enumerate(NAMES):
        mass = MASSES[i]
        f = A*mass
        md = f/UAX if i>=4 else 0.
        h,gr,extra = rating(i)
        # Dedicated photon trim for k', k'', 1PN and feedback. The main ion jets
        # deliver common acceleration even when transverse orbital trim is zero.
        trim = 1.5*(h+gr)+1.12*extra+.005*A
        # Local Moon/major-moon correction is budgeted separately below.
        light_acc=trim+(A if i<4 else 0.)
        heat_per_kg = G*mass/RADII[i]+l.GM/ORBIT[i]+ION
        power = md*(PLANET_SPEED**2/2+heat_per_kg)/.80
        # Simultaneous forward and braking banks include trim axes. Acceleration
        # of the station itself and a finite opening angle are in 20% reserve.
        irradiated = mass*light_acc*l.C/TRIM_FLUX
        clear_aperture=sqrt(irradiated/pi)
        d = max(12*RADII[i],sqrt(G*mass/.035),clear_aperture/.32,
                [0,0,0,0,2.85e9,2.0e9,.9e9,.72e9][i])
        # Provide a sun-image keepout through a sunward array. Projected area
        # still intercepts the rated laser power outside this central opening.
        clear_radius=2*RADII[i]+d*l.R/LOW[i]
        disk_r=sqrt(clear_radius**2+clear_aperture**2)
        # Gravity at the weakest point of the illuminated disk. Embed the
        # optical stock as ballast; the main plus trim force must reach the body.
        projection = (1+(disk_r/d)**2)**-1.5
        tractor = 1.2*(A+trim)*d*d/(G*projection)
        tile_area=pi*(3**2-.63**2)*(29.6/30)
        tiles=ceil(irradiated/tile_area)
        grav_trim=light_acc*d*d/(G*projection)
        thermal=power*.20/(.82*l.SIG*900**4)
        orbital_rate=sqrt(l.GM/ORBIT[i]**3)
        if i==2: orbital_rate=2*pi/(27.32*l.YR/365.25)
        fault_angle=orbital_rate*60
        repair=(A+trim)*(2*fault_angle+.5*fault_angle**2)
        units = ceil(1.2*f/1e8)
        # Oppositely orbiting vehicles populate three displaced rings. Vertical
        # support supplies the actual tractor pull; orbital motion supports the
        # much larger symmetric component without continuous hover power.
        ring_r=d*np.array([1.,1.08,1.16])
        zfrac=.20
        ring_mass=light_acc*ring_r**2/(G*zfrac)
        tide_budget=sum(ring_mass*3*l.GM*ring_r/LOW[i]**3)
        # Bound the additional force used to modulate ring height at the
        # specified tracking bandwidth. Faster corrections use a local reserve.
        mod_w=2*np.pi/(.20*l.YR)
        modulation=sum(ring_mass*zfrac*ring_r*mod_w**2)
        momentum_coeff=2*.999998*cos(radians(15))
        photon_force=mass*light_acc
        installed_light=l.C*(sqrt(3)*photon_force+tide_budget+modulation)/momentum_coeff
        installed_light=max(installed_light,photon_force*l.C)
        tiles=ceil(installed_light/(TRIM_FLUX*tile_area))
        inc=radians([7.005,3.395,0.,1.850,1.304,2.486,.773,1.770][i])
        node=radians([48.33,76.68,0.,49.56,100.47,113.66,74.02,131.78][i])
        normal=np.array([np.sin(inc)*np.sin(node),-np.sin(inc)*np.cos(node),np.cos(inc)])
        horizontal=A*sqrt(max(0.,1-float(normal@AXIS)**2))
        planets[name]=dict(initial_e_only_cancel_force_N=mass*horizontal,
            initial_e_only_photon_W_at_Fc=mass*horizontal*l.C,
            initial_stark_e_rate_per_Myr=1.5*horizontal*l.MYR/sqrt(l.GM/ORBIT[i]),
            departure_kg=mass,host_native_kg=M0[i],main_force_N=f,
            trim_bound_m_s2=h,relativity_allowance_m_s2=gr,photon_trim_rating_m_s2=trim,
            delivered_trim_W=installed_light,ring_radii_m=ring_r.tolist(),
            ring_mass_kg=ring_mass.tolist(),ring_displacement_fraction=zfrac,
            ring_modulation_rad_s=mod_w,ring_modulation_force_N=modulation,
            ring_tide_force_N=tide_budget,photon_momentum_per_P_over_c=momentum_coeff,rock_gravity_correction_bound_m_s2=extra,main_received_W=power,
            rated_mass_kg_s=md,consumable_kg=mass*(1-FINAL) if i>=4 else 0.,imported_stock_kg=0.,
            gravity_standoff_m=d,active_gravitating_mass_kg=tractor,trim_gravitating_mass_kg=grav_trim,
            trim_illuminated_m2=installed_light/TRIM_FLUX,trim_disk_radius_m=disk_r,solar_ray_keepout_m=clear_radius,gravity_projection_floor=projection,
            active_receiver_tiles=tiles,installed_receiver_tiles=3*tiles,solar_tide_to_local_g=3*l.GM*d**3/(LOW[i]**3*G*mass),trim_tile_aperture_m2=tile_area,trim_tile_dry_budget_kg=820.,
            trim_optics_mass_kg=820.*tiles,radiator_effective_area_m2=thermal,
            local_jet_cant_deg=PLANET_CANT,individual_exhaust_m_s=PLANET_SPEED,exhaust_half_angle_deg=3.,
            nearest_ray_impact_parameter_R=(d*np.sin(np.deg2rad(PLANET_CANT-3))-disk_r)/RADII[i],
            single_failover_s=60.,incremental_recovery_demand_m_s2=repair,
            reference_feedback_omega_rad_s=orbital_rate,mission_main_impulse_per_kg_m_s=DV,
            installed_gravitating_stock_kg=sum(ring_mass),representative_100MN_channels=units if i>=4 else 0,
            ram_work_J_kg=PLANET_SPEED**2/2+heat_per_kg,
            source='beamed photon momentum to gravity tractors' if i<4 else 'atmospheric mass drivers plus photon-supported trim tractors',
            zero_trim_outage_yr=.007*sqrt(l.GM/ORBIT[i])/(2*(A+trim)*l.YR))
    send = CHAIN['concentrated_sun_to_DC']*CHAIN['DC_to_light']*CHAIN['optical_delivery']
    # Split out satellite trim without double-counting their share of common force.
    # 12 A bounds residual transport if finite local banks stay >=0.5 standoff
    # from a moon and the adverse gravitational field is <=10 A. Larger rocky
    # main banks need their actual Earth-Moon differential below the separate
    # 2x rocky photon allowance. Both are explicit commissioning constraints.
    moons=satellite_controls(planets)
    moon_light=sum(v['additional_received_W'] for v in moons.values())
    pplanet = moon_light/send + sum(p['main_received_W']+p['delivered_trim_W'] for p in planets.values())/send
    intercepted = work/eta+pplanet
    area = 4*pi*(.2*l.AU)**2*intercepted/l.L
    capacity = 1.05*intercepted
    area_installed=1.05*area/FINAL**3.5
    earth=planets['EMB']
    earth_intercept=l.L*(RADII[2]/(2*l.AU))**2
    local_leak=1e-9*(earth['main_received_W']+earth['delivered_trim_W']+moons['Moon']['additional_received_W'])/earth_intercept
    disk_glint=.0005
    loss = 1-FINAL
    orbit = FINAL**(1/3)
    climate = dict(scale_a=orbit,relaxed_L_ratio=FINAL**3.5,
        relaxed_uncompensated_flux=FINAL**3.5/orbit**2,unrelaxed_uncompensated_flux=orbit**-2,
        # Credit no beneficial occultation. The absolute worst case isotropic
        # polar deposition left after escape work is paid can be blocked at Earth.
        max_isotropic_added_fraction=(work/.90-work)/l.L,
        sender_equatorial_heat_fraction=.001,route_min_earth_distance_AU=.8,
        local_heat_and_glint_fraction=local_leak+disk_glint,planet_equipment_earth_interception_upper=1e-9,irradiance_tracking_error=.002,
        shade_capacity=.15,supplement_capacity=.05,limit=.01)
    climate['upper_before_trim']=climate['unrelaxed_uncompensated_flux']+(climate['max_isotropic_added_fraction']+.001*capacity/l.L/.8**2+climate['local_heat_and_glint_fraction'])
    climate['lower_before_trim']=climate['relaxed_uncompensated_flux']-.001
    climate['shade_projected_m2']=.15*pi*6.371e6**2
    climate['supplement_aperture_m2']=.05*pi*6.371e6**2/.80
    climate['actuator_location']='Effective Earth-disk area; preserve solar spectrum, seasonal distribution and apparent disk. Distributed near-Earth shade and daylight reflectors.'
    climate['tracking_bound']=.0005+.0015+(climate['upper_before_trim']-1)*86400/RAMP
    climate['upper_after_trim']=max(0.,climate['upper_before_trim']-1-climate['shade_capacity'])+climate['tracking_bound']
    climate['lower_after_trim']=min(0.,climate['lower_before_trim']-1+climate['supplement_capacity'])-climate['tracking_bound']
    # Conservatively route all non-stellar non-jet watts to remote thermal exit
    # pupils. A finite hot sink is charged both in exergy and in radiance area.
    sink=805.
    radiator=790.
    emitting_fraction=1-np.sin(np.deg2rad(18.))
    emissivity=.90
    heat=capacity-1.05*work
    rt=4*pi*(.245*l.AU)**2
    thermal=dict(source_temperature_K=5772.,converter_sink_K=sink,exit_temperature_K=radiator,
        exergy_bound=1-4/3*sink/5772+(sink/5772)**4/3,rejected_upper_W=heat,
        exit_radius_AU=.245,equatorial_exclusion_deg=18.,directional_sky_fraction=emitting_fraction,
        emitting_pupil_fraction=.85,hemispherical_emissivity=emissivity,
        angular_radiance_capacity_W=.85*rt*emissivity*l.SIG*radiator**4*emitting_fraction,
        thermal_exit_area_m2=.85*rt,
        basis='Worst-case all energy except useful solar outflow thermalized. Angle-selective outward exit pupil at 0.245 AU. Outward rays to Earth lie within 15 degrees of its plane. 805 K heat sink and 790 K emitter.')
    sourceC=l.read(EX/'caplan_design.json')
    c=sourceC['future']
    cref=c['mission']['acceleration_m_s2']
    fusion_light=c['swarm']['intercepted_W']*A/cref/l.L
    # A confined polar source with a fixed launch footprint has a separate ram check.
    footprint=1e16
    launch=sqrt(sun_speed**2+2*l.B)
    density=mdot/(footprint*launch)
    ne=.875*density/l.MP
    column=3e6
    brem=1.69e-38*ne*(density/l.MP)*sqrt(10.)*column*footprint
    # Current-source battery sizing for autonomous switch between hot spares is a
    # delivered-energy obligation, not extra steady beam capacity.
    return dict(readiness='FUTURE-TECH',engine_type='laser-driven solar outflow',
        axis_ecliptic=AXIS.tolist(),mission=dict(clock_Myr=T/l.MYR,arrival_s=T,turn_s=T/2,ramp_s=RAMP,
        thrust_N=A*sum(NATIVE),sun_peak_reference_force_N=tr,solar_material_peak_force_N=A*(SUN0+sum(MASSES[:4])),acceleration_m_s2=A,peak_m_s=DV/2,
        distance_m=l.D,absolute_delta_v_m_s=DV,inertial_mass_kg=sum(NATIVE),mass_flow_export_kg_s=(SUN0+sum(MASSES[4:]))*A/UAX,
        mission_loss_kg=solar_spent+sum(MASSES[4:])*loss,solar_loss_fraction=solar_spent/SUN0,
        solar_engine_loss_kg=solar_spent,natural_solar_loss_kg=natural,initial_sun_kg=SUN0,
        end_sun_kg=(SUN0-NAT*T)*FINAL,end_system_kg=((SUN0+sum(MASSES[4:])-NAT*T)*FINAL+sum(MASSES[:4])),
        acceleration_events_SI=[[float(t),float(A*b)] for t,b in zip(TIMES,LEVEL)]),
        escape=dict(terminal_m_s=sun_speed,reference_flow_speed_m_s=U,axial_m_s=sun_speed*cos(radians(CONE)),cone_half_deg=CONE,footprint_m2=footprint,
        flow_kg_s=mdot,launch_speed_m_s=launch,ram_equivalent_T=sqrt(2*l.MU*1.05*mdot*launch/footprint),
        escape_work_W=work,incident_W_m2=work/.9/footprint,rooted_density_kg_m3=density,electron_density_m3=ne,
        single_zone_free_free_W=brem,assumed_column_m=column,assumed_electron_eV=10.,
        thomson_depth=ne*6.65246e-29*column,loss_allowance_W=work*(1/.90-1),
        equatorial_mass_flux_vs_isotropic_for_one_natural_wind=l.ref.WIND/mdot,
        meridional_plume_half_deg=3.,chain=CHAIN,efficiency=eta,
        polar_collector_W=work/eta,solar_binding_J_kg=l.B,ionization_J_kg=ION),
        planets=planets,major_moons=moons,climate=climate,thermal=thermal,swarm=dict(planet_collector_W=pplanet,total_collector_W=intercepted,
        rated_W=capacity,required_at_end_fraction=capacity/(l.L*FINAL**3.5),
        single_cover_aperture_m2=area,installed_aperture_m2=area_installed,
        maximum_outside_equatorial_8deg=1-np.sin(np.deg2rad(8.)),collection_radius_AU=.2,
        collector_stock_kg=.1*area_installed,all_sky_routing='Two polar relay networks, opposite side routed around the limb; includes optical delivery loss.',
        receiver_efficiency=.8),
        comparisons=dict(run_C_outflow_at_target_Lsun=sourceC['outflow_working']['swarm']['customers']['polar_outflow']['captured_W']*A/cref/l.L,
        run_C_fusion_at_target_Lsun=fusion_light,run_C_Jovian_D_kg_scaled=c['fuel_supply']['Jovian_D_mission_kg']*DV/(c['mission']['effective_full_rate_seconds']*cref),
        ideal_photon_power_all_planets_W=A*sum(MASSES)*l.C/2,
        ordinary_mass_driver_fraction_at_50km_s=1-exp(-DV/50000),hybrid_C_fusion_substitution_extra_W_per_N=(fusion_light*l.L-work/eta)/(A*sum(NATIVE))),
        mass_reference='Identical original epoch and masses in both twins. Earth, Moon and rocky planets retain native mass. Giant-system gas and native satellite material supply matched fractional loss.')
