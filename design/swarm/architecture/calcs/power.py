"""System boundaries are gross intercepted sunlight, transmitter DC, target RF and user DC."""
import math
from functools import lru_cache
import numpy as np
from scipy.stats import qmc
from inputs import *


def route_geometry():
    lo,hi=A['coexisting_band_AU']; s=math.sin(math.radians(A['latitude_limit_deg']))
    u=qmc.Sobol(4,scramble=True,seed=601).random_base2(16)
    # Area proportional radial population; longitude differences relative to users.
    r=np.sqrt(lo**2+u[:,0]*(hi**2-lo**2))
    z=s*(2*u[:,1]-1); t=np.sqrt(1-z*z); ph=2*np.pi*u[:,2]
    x=r[:,None]*np.column_stack((t*np.cos(ph),t*np.sin(ph),z))
    targets={'engine':(0.,0.,.4),'Mercury':(.387098,0.,0.),'Moon':(1.,0.,0.),'Earth':(1.,0.,0.)}
    routes={}
    for name,target in targets.items():
        d=np.asarray(target)-x
        dd=(d*d).sum(axis=1); b=(x*d).sum(axis=1)
        closest=np.clip(-b/dd,0,1)
        clear=(np.linalg.norm(x+closest[:,None]*d,axis=1)>B['network']['solar_clearance_AU'])
        # Minimum of x²+y²-tan²(5°) z² on the northern part of the segment.
        # Endpoints lie outside the corridor for all ordinary destinations.
        if name!='engine':
            g=math.tan(math.radians(5.))**2
            qa=(d[:,:2]**2).sum(axis=1)-g*d[:,2]**2
            qb=(x[:,:2]*d[:,:2]).sum(axis=1)-g*x[:,2]*d[:,2]
            umin=np.clip(-qb/np.where(qa>0,qa,1.),0,1)
            closest_cone=x+umin[:,None]*d
            clear &= ~((qa>0)&(closest_cone[:,2]>0)&((closest_cone[:,:2]**2).sum(axis=1)<g*closest_cone[:,2]**2))
        capfree=clear.copy()
        disc=b*b-dd*(r*r-CAP['radius_AU']**2)
        for sign in [-1,1]:
            v=(-b+sign*np.sqrt(np.maximum(0,disc)))/dd
            pz=x[:,2]+v*d[:,2]
            crosses=(disc>0)&(v>0)&(v<1)&(pz>CAP['radius_AU']*math.cos(math.radians(CAP['rim_deg'])))
            capfree &= ~crosses
        routes[name]=dict(no_cap_clear=float(clear.mean()),with_cap_clear=float(capfree.mean()),
                          max_distance_AU=float(np.sqrt(dd.max())))
    routes['compute']=dict(no_cap_clear=1.,with_cap_clear=1.,max_distance_AU=B['network']['compute_separation_AU'])
    return routes


def conversion():
    # P_tx_input is the available emitter input at the COL rating. Clip by true bus and terminal caps.
    pv=COL['P_electric_W']/COL['P_sun_intercepted_W']
    rated=COL.get('P_tx_input_W', COL['P_beamed_W']/BEAM['dc_to_beam_efficiency'])
    tx=min(rated,COL['P_electric_W'])/COL['P_sun_intercepted_W']
    return pv,tx


sys.path.insert(0,str(SWARM/'beaming/calcs'))
from network import route as beam_route


@lru_cache(maxsize=64)
def block(name,distance,load):
    ident={'engine':'station_demo','Mercury':'mercury','Moon':'moon','Earth':'earth','compute':'compute'}[name]
    rated=COL.get('P_tx_input_W',COL['P_beamed_W']/BEAM['dc_to_beam_efficiency'])
    result=beam_route(ident,load,{'design_range_AU':distance},rated)
    if name=='compute':
        # 31-deg rear feed seen obliquely by the edge-Sun receiver. Extra factor of two
        # is a design allowance for projection, shade clipping and near-field footprints.
        extra=result['source_DC_W']
        extra_light=result['source_launched_W']
        result['source_DC_W']+=extra
        result['source_launched_W']+=extra_light
        result['losses']['source_heat_W']+=extra-extra_light
        result['losses']['optical_spill_W']+=extra_light
    return result


def dispatch(sun,count,with_cap,routes,mercury_load=1e6,source=None,compute_blocks=None,only_local=False):
    pv,tx_frac=conversion()
    bus=sun*pv
    rated=COL.get('P_tx_input_W',COL['P_beamed_W']/BEAM['dc_to_beam_efficiency'])
    tx=min(count*rated,sun*tx_frac)
    if source is not None:
        bus,tx=source
    moon=read(SWARM/'moon/out/moon.json')
    # Fixed long-range plant footprints with power-on housekeeping, assessed at peak contact.
    demand={'engine':1e6,'Mercury':max(1e4,mercury_load),'Moon':moon.get('power_peak_dc_W',1e6),
            'Earth':A['allowances_W']['Earth'],'compute':1e4}
    # Scheduling in time can pool power from the entire fleet while a route is in view.
    # Small fleets cannot energize the long-range receiver even for one service block.
    shares={'engine':.10,'Mercury':.45,'Moon':.10,'Earth':.05}
    used=0.; losses={}; users={}
    for name in ['engine','Mercury','Moon','Earth','compute']:
        path=block(name,routes[name]['max_distance_AU'],demand[name])
        cost=path['source_DC_W']
        duty=routes[name]['with_cap_clear' if with_cap else 'no_cap_clear']*B['network']['service_availability_trial']
        horizon=path.get('geometric_horizon_upper_fraction_single_overhead_plane') or 1.
        duty*=horizon
        # Fleet-wide concurrent view is unproved. Use a per-visible-source derating as well
        # for startup. Local compute users may be replicated in integer power blocks.
        concurrent=tx*routes[name]['with_cap_clear' if with_cap else 'no_cap_clear']
        blocks=math.floor(concurrent/cost)
        if name=='compute':
            if compute_blocks is not None:
                blocks=min(blocks,compute_blocks)
            units=min(blocks*duty,(tx-used)*duty/cost)
        else:
            units=min(1.,blocks,tx*shares[name]/cost)*duty
        if only_local and name!='compute':
            units=0.
        live=units*cost
        used+=live
        for k,v in path['losses'].items():
            losses[k]=losses.get(k,0.)+units*v
        users[name]=dict(service_DC_W=units*demand[name],allocated_tx_DC_W=live,
                         emitted_first_hop_W=units*path['source_launched_W'],
                         first_receiver_incident_W=units*path['optical_receiver']['incident_W'],
                         full_contact_source_W_per_block=cost,net_DC_W_per_block=demand[name],operating_block_equivalents=units,
                         optical_receiver_area_per_block_m2=path['optical_receiver']['face_area_m2'],
                         optical_receiver_mass_per_block_kg=path['optical_receiver']['installed_tile_mass_kg'],
                         effective_receiver_face_m2=units*path['optical_receiver']['face_area_m2'])
    losses['unused_transmitter_bus_W']=tx-used
    gross_loss=sun-bus; local_bus=bus-tx
    delivered=sum(row['service_DC_W'] for row in users.values())
    residual=sun-(gross_loss+local_bus+delivered+sum(losses.values()))
    assert abs(residual)<=max(1e-9,1e-12*sun) and all(v>=-1e-10 for v in losses.values())
    return dict(intercepted_photospheric_W=sun,collector_bus_W=bus,available_tx_dc_W=tx,
                optical_reflection_and_source_heat_W=gross_loss,local_bus_and_headroom_W=local_bus,
                routes=users,losses=losses,total_user_DC_W=delivered,balance_residual_W=residual)


def cap_count():
    return read(DESIGN/'calcs/out/01_mirrors.json')['statite']['element_count']

def relayed(sun,count,with_cap,routes,mercury_load,source,blocks):
    """Collector sends only through rear field to the adjacent service node.
    The node can use its local DC or direct it to a second independently mounted terminal.
    """
    first=dispatch(sun,count,with_cap,routes,mercury_load,source,blocks,only_local=True)
    local=first['routes']['compute']
    available=local['service_DC_W']
    secondary=dispatch(available,count,with_cap,routes,mercury_load,(available,available),0)
    remote={k:v for k,v in secondary['routes'].items() if k!='compute'}
    forwarded=sum(v['allocated_tx_DC_W'] for v in remote.values())
    first['local_relay_DC_W']=available
    first['forwarded_relay_DC_W']=forwarded
    first['collector_to_relay_launched_W']=local['emitted_first_hop_W']
    first['collector_to_relay_incident_W']=local['first_receiver_incident_W']
    first['routes']={**remote,'compute':dict(local,service_DC_W=available-forwarded)}
    for k,v in secondary['losses'].items():
        if k!='unused_transmitter_bus_W':
            first['losses']['forward_'+k]=v
    first['total_user_DC_W']=sum(v['service_DC_W'] for v in first['routes'].values())
    first['balance_residual_W']=sun-first['optical_reflection_and_source_heat_W']-first['local_bus_and_headroom_W']-sum(first['losses'].values())-first['total_user_DC_W']
    assert abs(first['balance_residual_W'])<max(1e-9,sun*1e-12)
    return first
