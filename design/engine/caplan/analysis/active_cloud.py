"""Paired first-passage samples with the D ramp, variable solar GM and a protected arm."""
import argparse
import ctypes as ct
from pathlib import Path
import subprocess
import tempfile
import numpy as np
from scipy.stats import t
from scipy.special import j0,j1
import rebound
from active_control import A, T, DV, RAMP, UAX, AXIS, SUN0, G, NAT, l, save, EX
from cloud_history import initial_conditions, SOURCE
from cloud_flux import measure

COUNT = 4e10   # Vokrouhlicky et al. normalization adopted by C_oort/RESULT.md
END = T/l.YR+2e6


def census(power,step,belt=False):
    """Mass drift is sampled at the drift midpoint. Split steps at all transitions."""
    if rebound.__version__ != '5.2.3':
        raise RuntimeError('Cloud kernel ABI requires REBOUND 5.2.3')
    mu = SUN0*G*l.YR**2/l.AU**3
    states, weights = initial_conditions(power,mu)
    if belt:
        # Include classical, scattered, detached and transitional inner-cloud
        # families. Randomize node, perihelion and epoch. Coordinates are ICRS.
        from scipy.stats import qmc
        from active_planets import kepler
        groups=[(45,42,2),(60,35,15),(100,35,15),(480,76,12),(1500,76,45)]
        samples=qmc.Sobol(3,scramble=True,seed=331).random_base2(power)*360
        tilt=np.deg2rad(23.4392911)
        rot=np.array([[1,0,0],[0,np.cos(tilt),-np.sin(tilt)],[0,np.sin(tilt),np.cos(tilt)]])
        states=np.array([kepler([aa,1-qq/aa,inc,L,peri,node],mu).reshape(2,3)@rot.T
                         for aa,qq,inc in groups for L,peri,node in samples]).reshape(-1,6)
        states=np.ascontiguousarray(states)
    old=(SOURCE/'integrate.c').read_text()
    start=old.index('        for (int k=0; k<steps; ++k)')
    end=old.index('            kick(&p',start)
    # For protected bodies cancel the Galactic tide as well as the main fictitious
    # acceleration. The fixed-sign radial solar mass change remains in all driven arms.
    src=old[:start]+f'''
        double elapsed=0., mu0=mu, trip={T/l.YR:.17g}, ramp={RAMP/l.YR:.17g};
        const double edge[]={{ramp,trip/2-ramp,trip/2,trip/2+ramp,trip-ramp,trip,{END:.17g}}};
        double absdv=0.;
        for (int j=0;j<7;j++) while (elapsed<edge[j]) {{
            double h=fmin({step:.17g},edge[j]-elapsed), mid=elapsed+h/2;
            double level=j==0?mid/ramp:j==1?1.:j==2||j==3?(trip/2-mid)/ramp:j==4?-1.:j==5?(mid-trip)/ramp:0.;
            double sign=reverse==1?level:0.;
            double dv=fabs(level)*h*{A*l.YR:.17g};
            double mu=mu0*(1-{NAT*l.YR/SUN0:.17g}*mid)*exp(reverse ? -(absdv+dv/2)/{UAX:.17g}:0.);
            absdv+=dv;
''' + old[end:]
    src=src.replace('if (k+1==burn) {','elapsed+=h; if (elapsed==trip) {')
    src=src.replace('out[8]=energy(p,mu);',f'out[8]=energy(p,mu*(1-{NAT*l.YR/SUN0:.17g}*{END:.17g})*exp(reverse ? -absdv/{UAX:.17g}:0.));')
    if belt:
        src=src.replace('if (q < 15) {','out[6]=out[6]<0?q:fmin(out[6],q); if (q < 15) {')
        src=src.replace('out[6]=energy(p,mu);','/* out[6] carries minimum physical perihelion */')
    tilt=np.deg2rad(23.4392911)
    x,y,z=-AXIS
    force=np.array([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)])*A*l.YR**2/l.AU
    gal=np.array([-.867666149,-.1980763734,.4559837762])
    tide=4*np.pi*.1*l.GM/(3.085677581491367e16**3)*l.YR**2
    bins=np.array([0.,T/l.YR/4,T/l.YR/2,3*T/l.YR/4,T/l.YR,END])
    result={}
    with tempfile.TemporaryDirectory(dir=l.BASE/'analysis',prefix='cloud-d-') as tmp:
        code=Path(tmp)/'ensemble.c'
        code.write_text(src)
        so=code.with_suffix('.so')
        subprocess.run(['gcc','-O3','-fopenmp','-fPIC','-shared',str(code),'-I'+str(SOURCE/'out'),
                        rebound.clibrebound._name,'-lm','-o',str(so)],check=True)
        run=ct.CDLL(str(so)).ensemble
        arr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        I,F=ct.c_int,ct.c_double
        run.argtypes=[I,arr,arr,F,F,I,I,I,I,arr,arr,F,F]
        run.restype=None
        for arm,mode in [('natural',0),('unprotected',1),('shepherded',2)]:
            out=np.full((len(states),13),-1.)
            run(len(states),states,out,mu,step,0,0,mode,0,force,gal,tide if mode!=2 else 0.,2e5)
            rows={}
            if belt:
                for j,(aa,qq,inc) in enumerate(groups):
                    qs=out[j*len(samples):(j+1)*len(samples),6]
                    rows[str(aa)]=dict(start_q_AU=qq,inc_deg=inc,min_observed_q_AU=qs[qs>=0].min(),
                                       no_turning_point=int((qs<0).sum()),below_5AU_count=int(((qs>=0)&(qs<5)).sum()))
                result[arm]=rows
                continue
            for edge,w in weights.items():
                reps=w.reshape(8,-1).sum(axis=1)
                strip=(out[:,8]>0)&(out[:,9]>2e5)&(out[:,10]>0)
                for col,radius in ((1,5),(2,1)):
                    hit=(out[:,col]>=0)&(out[:,col]<=out[:,0]+.01)
                    # Direct means the first passage below 15 AU also reaches target.
                    frac=(w*hit).reshape(8,-1).sum(axis=1)/reps
                    rates=[COUNT*(w*hit*(out[:,col]>=lo)*(out[:,col]<hi)).sum()/w.sum()/(hi-lo)
                           for lo,hi in zip(bins,bins[1:])]
                    rows[f'q{edge}_{radius}AU']=dict(replicate_fractions=frac.tolist(),per_year=COUNT*frac.mean()/END,
                        per_year_by_window=rates,raw_hits=int((hit&(w>0)).sum()),stripped_fraction=(w*strip).sum()/w.sum())
            result[arm]=rows
    if belt:
        return dict(window_Myr=END/1e6,step_yr=step,orientations_per_family=len(samples),arms=result,
                    scope='Sampled restricted solar gravity, variable mass, common thrust and Galactic tide; perturbations from discrete planets and stellar encounters excluded.')
    return dict(count=int(COUNT),diameter_min_km=1,semimajor_axis_AU=[3000,100000],direct_definition_AU=15,
        initial_q_cuts_AU=[15,32],solar_axis_ecliptic=AXIS.tolist(),sample_count=len(states),step_yr=step,
        bin_edges_yr=bins.tolist(),window_yr=END,arms=result,kernel_sha256=l.sha(SOURCE/'integrate.c'),
        initial_condition_sha256=l.sha(SOURCE/'experiment.py'))


def background(power,step):
    # Weak reference acceleration selects a narrow energy proposal for the rare NATURAL arm.
    # No drive from this backward comparison is used. Natural GM varies by <3e-7 here.
    ref=measure(2e-14,power,step,first_years=END)
    return {k:v['tide_replicates'] for k,v in ref['results'].items()}


def defense():
    data=l.read(EX/'active_cloud_fine.json')
    ref=l.read(EX/'active_cloud_background.json')
    rows={}
    # Count-based fault containment; no factorization of search or service failures.
    belt_count=10_000_000_000
    miss_count=200
    missing=miss_count/(COUNT+belt_count)
    short_window=min(np.diff(data['bin_edges_yr']))
    leak_rate=miss_count/short_window
    for cut in (15,32):
        for r in (1,5):
            key=f'q{cut}_{r}AU'
            free=np.array(ref[f'initial_q_{cut}_direct_{r}_AU'])*COUNT/END
            drive=np.array(data['arms']['unprotected'][key]['replicate_fractions'])*COUNT/END
            low=free.mean()-t.ppf(.95,7)*free.std(ddof=1)/np.sqrt(8)
            hi=drive.mean()+t.ppf(.95,7)*drive.std(ddof=1)/np.sqrt(8)
            rows[key]=dict(natural_per_yr=free.mean(),natural_lower95_per_yr=low,
                unprotected_per_yr=drive.mean(),excess_per_yr=drive.mean()-free.mean(),drive_upper95_per_yr=hi,
                worst_missed_per_yr=miss_count/END,allowable_missed_fraction=low*END/COUNT,
                strict_natural_with_misses=bool(miss_count/END<=low))
    # Match Sun and cancel vertical tide for every tagged object. Local low-thrust
    # drive slowly consumes native volatiles. No terminal encounter is required.
    mass=np.pi/6*1000**3*500
    tide=4*np.pi*.1*l.GM/(3.085677581491367e16)**3*2e5*l.AU
    u=50000.
    dv=DV+tide*END*l.YR
    prop=mass*(-np.expm1(-dv/u))
    power=mass*(A+tide)*u/(2*.65)
    # Qualified local survey at 1 AU neighbor range by reflected SUNLIGHT is
    # especially implausible at aphelion. Explicit local illumination budget.
    # Distributed survey has range 0.05 AU, driven by fly-through coverage.
    albedo=.04
    radius=.05*l.AU
    photons=10000
    photon_J=6.62607015e-34*l.C/600e-9
    receive_m2=100.
    dwell=10.
    flux=photons*photon_J*4*np.pi*radius**2/(albedo*np.pi*500**2*receive_m2*.3*dwell)
    # Passive guard shells are a second opportunity to discover missed inbound
    # bodies. Cubed-sphere nearest-center distance <=sqrt(2)*R/n. The link
    # assumes a tumbling, sunlit 1 km nucleus. Confusion is charged separately.
    shells=[]
    for r,n in [(150,256),(100,192)]:
        reach=np.sqrt(2)*r/n
        projected=np.pi*500**2
        thermal=l.L/(4*np.pi*(r*l.AU)**2)*projected*(1-albedo)
        # Conservative 5% of bolometric power in the observing band, 20% throughput.
        rate=thermal*.05*.2*100/(4*np.pi*(l.AU**2))/(6.62607015e-34*l.C/100e-6)
        integration=600.
        shells.append(dict(radius_AU=r,units=6*n*n,face_subdivisions=n,qualified_range_AU=1.,
            nearest_center_bound_AU=reach,minimum_shell_dwell_yr=2*(1-reach)*l.AU/(12000*l.YR),
            aperture_m2=100.,band_center_um=100.,reference_signal_photons_s=rate,
            integration_s=integration,background_photons_s_for_SNR5=rate**2*integration/25-rate,
            cadence_s=86400.,minimum_survey_field_deg2=(4*np.pi)*(180/np.pi)**2*integration/86400,relative_speed_limit_m_s=12000.))
    # Error tracking about a mass-losing central orbit. A 90-day outage has a
    # recoverable velocity error even at the outer edge. Stations run locally.
    tau=3*l.YR
    outage=.25*l.YR
    unmodeled=.001*A
    max_g_gradient=2*l.GM/(14*l.AU)**3
    pos_error=.5*(A+tide)*outage**2
    vel_error=(A+tide)*outage
    repair=2*vel_error/tau+pos_error*(1/tau**2+max_g_gradient)
    radio_wait=2e5*l.AU/l.C
    science_mass=2.05*l.M/332946
    electric_per_kg=(A+tide)*u/(2*.65)
    upper_fission=power*T/(.3*8e13)+mass*tide*u/(2*.65)*2*l.MYR/(.3*8e13)
    # The reference one-kilometre head is repeated with object mass. Larger
    # bodies cannot be costed as one small reference cartridge each.
    head_capacity=1.5e6
    min_units=int(3*(COUNT+belt_count))
    mass_scaled_units=3*int(np.ceil(1.25*science_mass*electric_per_kg/head_capacity)+COUNT+belt_count)
    effective_area=8*2*(11.2*3.2-(4-np.pi)*.3**2)*.65
    rejected=power/.65-power*.65
    capacity_heat=effective_area*.85*l.SIG*740**4
    max_range=2.1e5*l.AU    # aphelion plus routing and mass loss allowance
    wavelength=1e-6
    pupil=1e6
    arg=np.pi*pupil*500/(max_range*wavelength)
    airy=1-j0(arg)**2-j1(arg)**2
    encircled=.60*airy       # bandwidth, phase and centroid loss
    fleet_electric=science_mass*electric_per_kg
    emitted=1.25*fleet_electric/(encircled*.65)
    from active_control import CHAIN
    captured=emitted/(CHAIN['concentrated_sun_to_DC']*CHAIN['DC_to_light']*.95)
    return dict(goal='At most 0.001 additional km-class direct first entries per year into either 1 or 5 AU in each quarter-trip interval and in the two Myr coast. Also evaluate strict nonincrease against both natural twins.',
        rate_rows=rows,reference_inventory=int(COUNT),additional_Kuiper_inventory= int(belt_count),
        radius_fiducial_m=500.,density_kg_m3=500.,body_kg=mass,
        unavailable_inventory_ceiling=miss_count,managed_unavailable_fraction=missing,
        available_fleet=min_units,mass_scaled_upper_installed_heads=mass_scaled_units,
        number_basis='Three independent replaceable stations per object, each with enough parallel 1.5 MW heads for its mass. Upper bound uses ceil(z)<z+1.',
        comet_mass_inventory_sensitivity_kg=science_mass,unit_force_N=mass*(A+tide),
        unit_electric_W=power,unit_capacity_W=head_capacity,exhaust_m_s=u,drive_efficiency=.65,
        total_impulse_per_kg_m_s=dv,propellant_per_body_kg=prop,propellant_fraction=prop/mass,
        power_source='Sun-powered coherent links to deployable receiver films; local stored energy during interruptions.',
        optical_power=dict(wavelength_m=wavelength,coherent_pupil_m=pupil,reference_receiver_diameter_m=1000.,
            max_range_m=max_range,perfect_airy_fraction=airy,credited_capture=encircled,light_to_electric=.65,
            rated_emitted_W=emitted,collector_W=captured,filled_pupils_at_10MW_m2=int(np.ceil(emitted/(1e7*np.pi*(pupil/2)**2))),
            receiver_area_per_kg_m2=np.pi*500**2/mass,receiver_film_stock_kg=.1*np.pi*500**2*science_mass/mass,
            energy_storage_J_per_head=power*outage,storage_kg_at_1MJ_kg=power*outage/1e6,
            point_ahead_knowledge_m=5000.,one_way_light_time_yr=max_range/l.C/l.YR,
            basis='A 1 km receiving film per reference nucleus. Scale using parallel independent pupils for larger bodies. Worst-range rating applies simultaneously; independent branches carry 25% headroom.'),
        fission_alternative=dict(heat_J_per_kg_fuel=8e13,thermal_to_electric=.3,
            fuel_upper_per_body_kg=upper_fission,fleet_fuel_kg=upper_fission*science_mass/mass),
        heat_to_reject_W=rejected,qualified_radiator_capacity_W=capacity_heat,
        fleet_peak_electric_W=science_mass*electric_per_kg,
        all_missing_first_entries_per_year_upper=leak_rate,passage_limit_per_year=.001,
        margin_to_5AU_after_fault_AU=15-5-(pos_error+vel_error*tau+unmodeled*tau**2)/l.AU,
        outage_s=outage,repair_time_constant_s=tau,recovery_extra_m_s2=repair,
        local_feedback_required=True,one_way_outer_latency_yr=radio_wait/l.YR,
        optical_guard_shells=shells,guard_observatories=sum(v['units'] for v in shells),
        missed_fraction_zero_miss_trials_95=int(np.ceil(np.log(.05)/np.log1p(-missing))),
        detection=dict(qualified_range_AU=.05,local_receiver_area_m2=receive_m2,albedo=albedo,photons=photons,
                       dwell_s=dwell,irradiance_on_object_W_m2=flux,all_sky_isotropic_transmitter_equivalent_W=4*np.pi*radius**2*flux,
                       limitation='Known-field illumination link only; background, survey time, angular confusion and catalog completeness require measured selection functions.'),
        protected_dynamics='Cancel common drive and Galactic vertical tide. Remaining force central, decreasing GM implies nondecreasing osculating perihelion. Keep tracking and transverse torque bounded including outages.',
        kuiper='Same control applies to modeled KBOs with initial q>=15 AU. Resonance, scattering and pre-existing crossers require additional trajectory tracking and a separate population census.',
        measured_coverage=False,conditional_proxy_pass=bool(leak_rate<=.001 and all(
            v['raw_hits']==0 for v in data['arms']['shepherded'].values())),
        period_scope='Averages for the declared windows. A burst inside a window is unconstrained. Strict natural comparison with finite misses unresolved when the natural denominator is zero.',
        earth_impact_sensitivity_per_Myr=1e6*2.4e-9*leak_rate,
        impact_sensitivity_basis='Illustrative mean collision probability per first passage. Driven sky distribution, repeat returns, small objects, fragments and actual impact background not calibrated.')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['coarse','fine','background','belt'])
    args=p.parse_args()
    if args.stage=='belt':
        result=census(6,25.,True)
    elif args.stage=='background':
        result=background(15,1000.)
    else:
        result=census(12 if args.stage=='coarse' else 14,2000. if args.stage=='coarse' else 1000.)
    save('active_cloud_'+args.stage+'.json',result)
