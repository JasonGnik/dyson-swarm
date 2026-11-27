"""Absolute receiver-plane quadrature. All performance curves below are sensitivity models."""
import math
import numpy as np
from scipy.optimize import brentq
from scipy.special import j1
from conversion import efficiency
from physics import AU, CORE, BROAD, GUARDED, SIGMA, P

R=P['round2']
FLUX=np.geomspace(1e-9,1e5,900)
CURVES={k:np.array([efficiency(k,x) for x in FLUX]) for k in ('rf_space','optical_space')}

def eta(k,f):
    return np.interp(np.log(np.maximum(f,1e-30)),np.log(FLUX),CURVES[k],left=0)

def plane(diameter,wavelength,distance,side,n,offset=0,broad=1,core=1):
    """Unit launch in watts. Midpoint cells integrate a square. No contribution from unmodeled halo."""
    c=((np.arange(n)+0.5)/n-0.5)*side
    radius=np.hypot(c[:,None]-offset,c[None,:])
    x=np.maximum(1e-15,math.pi*diameter*radius/(wavelength*distance*broad))
    peak=core*math.pi*diameter**2/(4*(wavelength*distance*broad)**2)
    return peak*(2*j1(x)/x)**2,peak

def net_density(k,f,mode='sleep'):
    gross=f*eta(k,f)*0.96
    return (gross-.05 if mode=='live' else np.maximum(gross-.05,-R['economics']['sleep_W_m2']))

def optical_trade():
    wavelength=1.064e-6
    full=GUARDED*wavelength*AU/5
    rows=[]
    for hops in (1,2,3):
        for scale in (.05,.1,.25,.5,1):
            side=full*scale/hops
            shape,_=plane(5,wavelength,AU/hops,side,161,offset=full*.05/hops,broad=BROAD,core=CORE)
            capture=float(shape.mean()*side**2)
            for mode in ('live','sleep','passive'):
                demand=1e6
                spill=0.
                active_fraction=0.
                for _ in range(hops):
                    # Passive idealization concentrates all intercepted rays 4:1 with 75% throughput.
                    ratio=4 if mode=='passive' else 1
                    optics=.75 if mode=='passive' else 1.
                    def export(launch):
                        flux=shape*launch*ratio*optics
                        return net_density('optical_space',flux,mode).mean()*side**2/ratio
                    hi=1e7
                    while export(hi)<demand:
                        hi*=10
                    launch=brentq(lambda x:export(x)-demand,0,hi)
                    flux=shape*launch*ratio*optics
                    active_fraction=float((flux*eta('optical_space',flux)*.96>0.0495).mean()) if mode!='live' else 1.
                    spill+=launch*(1-capture)
                    demand=launch/.35
                rows.append(dict(hops=hops,scale=scale,mode=mode,side_m=side,absolute_offset_m=.05*full/hops,
                                 capture=capture,screen85=capture>=.85,source_DC_W=demand,
                                 sum_spill_W=spill,source_nearest_active_fraction=active_fraction,
                                 source_nearest_peak_W_m2=float(flux.max()),
                                 tile_and_optics_kg=hops*side**2*(5.568/ratio+(.1 if mode=='passive' else 0)),
                                 qualified_export_W=0))
    return rows

def thermal_tiles():
    f,pk=plane(5,1.064e-6,AU*.0001,17,17,.85,BROAD,CORE)
    f=f*4944
    rows=[]
    for env in [5,45,55]:
        for gain in [0,0.75,1]:
            # Engineering envelope; zero lower bound for unmeasured illuminated IV and electronics.
            def equiv(dc):
                heat=env+f-dc
                view=np.clip(heat/(SIGMA*(300**4-120**4)),.112,.82)
                return (120**4+heat/(view*SIGMA))**.25,view
            dc_off=np.full(f.shape,-.0005)
            off_temp,_=equiv(dc_off)
            temp=off_temp
            for _ in range(30):
                gross=f*eta('optical_space',f)*np.clip(1-.004*(temp-300),.85,1.15)*gain*.96
                dc_on=gross-.05
                temp,_=equiv(dc_on)
            dc=np.where((off_temp>=285)&(temp<=315)&(gross>.10),dc_on,dc_off)
            # A threshold-straddling tile gates on and off. Solve mean DC at its 285 K
            # switching point rather than alternating an unconverged fixed point.
            straddle=(off_temp>=285)&(temp<285)&(gross>.10)
            at_threshold=env+f-.112*SIGMA*(285**4-120**4)
            dc=np.where(straddle,at_threshold,dc)
            temp,view=equiv(dc)
            residual=env+f-dc-view*SIGMA*(temp**4-120**4)
            rows.append(dict(environment_W_m2=env,gain=gain,export_W=float(dc.sum()),min_K=float(temp.min()),max_K=float(temp.max()),
                             live_fraction=float((dc>0).mean()),maximum_thermal_residual_W_m2=float(np.max(abs(residual)))))
    t=300.
    for _ in range(1800):
        t+=(5+.0005-.112*SIGMA*(t**4-120**4))/2800
    return dict(rows=rows,tile_sample_peak_W_m2=float(f.max()),absolute_core_peak_W_m2=4944*pk,
                dark_300K_required_W_m2=.112*SIGMA*(300**4-120**4),dark_45W_equilibrium_K=(120**4+45/(.112*SIGMA))**.25,
                absorbed_increment_W=(55-5)*289,projected_aux_absorber_m2_at_1AU=(55-5)*289/(1361*.8),
                eclipse_1800s_dark_K=t,restart_to_285K_from_eclipse_kWh=max(0,285-t)*2800*289/3.6e6,
                heater_electric_credit_W=0,qualified_W=0)
    
def regional():
    s=R['regional']
    wave=s['wavelength_m']
    launch=s['launched_W']
    side=s['receiver_side_m']
    rows=[]
    for distance in s['ranges_km']:
        for name,(span,illum,phase,extra) in s['configurations'].items():
            L=distance*1000
            fill=(s['emitting_diameter_m']/span)**2
            coherent=math.exp(-phase**2)
            usable=fill*coherent*illum
            g,peak=plane(span,wave,L,side,201,core=usable)
            g*=launch
            # Cauchy bound for any amplitude/phase on the emitting area under scalar aperture assumptions.
            absolute_bound=launch*math.pi*(s['emitting_diameter_m']/2)**2/(wave*L)**2
            single=net_density('rf_space',g)
            rows.append(dict(configuration=name,range_km=distance,span_m=span,emitting_area_m2=math.pi,
                             launch_W=launch,source_DC_W=launch/s['dc_launch_eff'],receive_m2=side**2,
                             fill=fill,phase_gain=coherent,credited_core_fraction=usable,
                             absolute_capture=float(g.mean()*side**2/launch),uncredited_W=launch-float(g.mean()*side**2),
                             center_core_W_m2=peak*launch,worst_single_W_m2=absolute_bound,
                             worst_two_coherent_W_m2=4*absolute_bound,worst_two_incoherent_W_m2=2*absolute_bound,
                             two_coherent_allowed_power_fraction_each=min(1,s['accepted_aggregate_W_m2']/(4*absolute_bound)),
                             open_circuit_skin_max_K=(120**4+(5+absolute_bound)/(.112*SIGMA))**.25,
                             available_net_W=max(0,float(single.mean()*side**2)),standby_deficit_W=max(0,-float(single.mean()*side**2)),
                             active_fraction=float((single>0).mean()),all_live_signed_W=float(net_density('rf_space',g,'live').mean()*side**2),
                             source_increment_kg=extra))
    return rows

def ranked_optical(hardware):
    # A BPP is a second moment; the broadened circular model is a sensitivity and cannot certify encircled energy.
    rows=[]
    for bpp in [2,3.3,5,6]:
        w=1.074e-6
        width=math.pi*bpp*1e-6/w
        for side in (17,50,100):
            g,_=plane(5,w,AU*.0001,side,151,.85,width,.95)
            flux=g*hardware['dedicated_optical_post_train_W']
            net=net_density('optical_space',flux)
            rows.append(dict(BPP_mm_mrad=bpp,trial_spot_width_factor=width,side_m=side,
                        optimistic_warm_export_W=max(0,float(net.mean()*side**2)),
                        capture=float(g.mean()*side**2),cold_qualified_W=0,
                        incremental_bay_and_source_mass_kg=math.ceil(side/10)**2*hardware['bays']['optical_space']['mass_kg']+hardware['dedicated_optical_cost_floor_kg']))
    return rows

def distant_joint(old_routes):
    """Screen fixed R1 launch, not a resized receiver. Charge sleeping electronics on the entire field."""
    rows=[]
    for r in old_routes:
        if r['destination'] not in ('moon','earth'): continue
        side=r['optical_receiver']['projected_square_side_m']
        L=r['geometry']['design_range_AU']*AU
        g,pk=plane(5,1.064e-6,L,side,201,side*.05,BROAD,CORE)
        f=g*r['source_launched_W']
        for env in (5,55):
            for gain in (0,.75,1):
                gross=f*eta('optical_space',f)*.96*gain
                cold=(120**4+(env+f+.0005)/(.112*SIGMA))**.25
                # Under these particular far-field irradiances, no pixel straddles the
                # threshold. Test this explicitly to avoid a thermostat discontinuity.
                live=(gross>.1)&(cold>=285)
                dc=np.where(live,gross-.05,-.0005)
                heat=env+f-dc
                view=np.clip(heat/(SIGMA*(300**4-120**4)),.112,.82)
                temp=(120**4+heat/(view*SIGMA))**.25
                assert np.all((~live)|((temp>=285)&(temp<=315)))
                rows.append(dict(destination=r['destination'],environment_W_m2=env,gain=gain,live_fraction=float(live.mean()),
                   signed_field_DC_W=float(dc.mean()*side**2),export_to_gateway_W=max(0,float(dc.mean()*side**2)),
                   min_K=float(temp.min()),max_K=float(temp.max()),mean_launch_flux_W_m2=float(f.mean()),
                   supplemental_solar_absorber_projected_m2_at_1AU=max(0,env-5)*side**2/(1361*.8),
                   supplemental_electric_W=0,qualified_W=0))
    return rows

def regional_area_trade():
    s=R['regional']
    rows=[]
    for km in s['ranges_km']:
        for side in (10,20,40,70,100):
            unit,_=plane(2,s['wavelength_m'],km*1000,side,121,core=.88*math.exp(-.08**2))
            f=unit*s['launched_W']
            for mode in ('individual','passive_common'):
                if mode=='individual':
                    density=net_density('rf_space',f)
                    net=float(density.mean()*side**2)
                else:
                    # Optimistic architecture: zero tile drain, 0.85 DC combining,
                    # 1 W metering per 10 m bay. Same RF efficiency curve, unverified at low flux.
                    net=float((f*eta('rf_space',f)).mean()*side**2*.85*.96-math.ceil(side/10)**2)
                rows.append(dict(range_km=km,side_m=side,mode=mode,signed_W=net,
                            capture=float(unit.mean()*side**2),bay_count=math.ceil(side/10)**2))
    return rows

def fixed_geometry_challenge():
    """Independent four-window passive test mask. Fixed phases, no steering or active control."""
    rows=[]
    s=R['regional']
    for km in s['ranges_km']:
        L=km*1000;w=s['wavelength_m'];side=100
        for name,(span,illum,phase,_) in s['configurations'].items():
            if name=='connected':
                centers=[(0,0)];diam=2
            else:
                diam=1
                span=max(1+math.sqrt(2),span)
                c=(span-diam)/(2*math.sqrt(2))
                centers=[(a*c,b*c) for a in [-1,1] for b in [-1,1]]
            def integrate(n):
                coords=(np.arange(n)+.5)*side/n-side/2
                xx,yy=np.meshgrid(coords,coords)
                stack=[]
                for cx,cy in centers:
                    d2=(xx-cx)**2+(yy-cy)**2
                    arg=np.maximum(1e-15,math.pi*diam*np.sqrt(d2)/(L*w))
                    stack.append((2*j1(arg)/arg)*np.exp(1j*math.pi*d2/(w*L)))
                u=np.array(stack)
                # Independent Gaussian static offsets, expectation of intensity with cross terms.
                gain=math.exp(-phase**2)
                field=(gain*abs(u.sum(axis=0))**2+(1-gain)*(abs(u)**2).sum(axis=0))/len(centers)**2
                peak=s['launched_W']*math.pi/(L*w)**2
                flux=illum*peak*field
                return (float(flux.mean()*side**2/1000),float(net_density('rf_space',flux).mean()*side**2),float(flux.max()))
            cap,net,pk=integrate(201);c2,n2,_=integrate(401)
            rows.append(dict(range_km=km,configuration=name,span_m=span,windows=len(centers),
                source_area_m2=math.pi,capture=c2,signed_receiver_W=n2,peak_sample_W_m2=pk,
                capture_grid_delta=abs(cap-c2),net_grid_delta_W=abs(net-n2),
                model='Expected fixed unsteered pupil; includes interference lobes on receiver and quadratic propagation of window centers. Isolated subwindow Airy approximation; aggregate 2 W/m² trial safety budget independently bounded.'))
    return rows
