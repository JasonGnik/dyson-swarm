"""Electrical load flow and steady-state power dispatch on the installed pair."""
import math
import numpy as np
from scipy.optimize import brentq

RHO=4.2e-8  # ASSUMPTION, hot aluminium ohm metre
RTIM=math.log(.0625/.016)/(2*math.pi*160*.0012)+.85
REND=(1.25*math.log(.354/.0829)/(2*math.pi*(160*.0012+600*.0018))+.025)/4
RMPPT=1.3*math.log(1.03/.13)/(2*math.pi*(160*.0007+600*.0008))+.025


def string_resistance():
    # CAD ribbon centreline upper bound from the two-cell link in photonics.py.
    # At up to 430 K use an assumed hot copper resistivity 2.70e-8 ohm m. Parallel
    # links each carry half the string current. Include back-contact via drop.
    rho=2.70e-8
    tab_m=(62.5-2+.9-2*0.6+2*math.hypot(.6,1.6))*.001
    tab=316*rho*tab_m/(2*.0016*.000060)
    turn=3*rho*math.hypot(.042,.0625)/(2*math.pi*.00018**2)
    via=2*320*rho*.000105/(2*.0009*.0032)
    # Two bonded landings each hop, two parallel strips. Maximum resistance
    # per landing set by coupon acceptance of a hot completed string.
    land=319*2*.00020/2
    terminal=rho*(math.dist((0,0,0),(.01225,.01775,.001887))/(math.pi*.00025**2)
                  +math.hypot(.010,.002)/(math.pi*.00026**2)+.003887/(2*math.pi*.00026**2))
    # The two collector rails carry five string currents after merging. Use
    # their entire maximum half span for that current on both paths as a bound.
    collector=2*rho*.600/(.008*.0003)+2*rho*.052/(math.pi*.00105**2)
    return dict(flat_link_length_m=tab_m,parallel_tab_resistance_ohm=tab,
                three_turns_ohm=turn,via_ohm=via,landing_ohm=land,terminal_ohm=terminal,
                internal_string_ohm=tab+turn+via+land+terminal,cassette_collector_loop_ohm=collector,
                string_count=500,fuse_and_blocking_drop_V=.5,fuse_resistance_ohm=.010,
                hot_copper_resistivity_ohm_m=rho,mppt_minimum_input_V=53.)


def load_flow(tile_W, noncustomer_W, voltage, routes):
    # Two independently regulated half-height 48 V circuits per leaf.
    # Polarity and mass are accounted on both go and return paths below.
    rail=tile_W.reshape(2,13,6)
    # Eight 2 W switches draw from existing tile POL rails at first row.
    other=np.zeros_like(rail)
    other[:,0,[0,2,3,5]]=2.
    power=((rail+other)/.955).reshape(2,13,2,3).transpose(0,2,1,3)
    r_tap=2*1.3*2.2e-8/4e-6
    # Per active circuit there are two paralleled downleads from two current-
    # sharing converters. Bound parallel branch losses with equal maximum lengths.
    r_drop=(2*routes['downlead_m']*RHO/105e-6+4*.000012)/2
    # Conservative root-fed bound. Route entire 14 m stock at 13 segment steps.
    r_seg=2*14/13*RHO/210e-6
    V=np.full_like(power,48.)
    for _ in range(25):
        I=power/V
        seg=np.flip(np.cumsum(np.flip(I.sum(axis=3),axis=2),axis=2),axis=2)
        Vnew=48.-r_drop*seg[:,:,0,None,None]-(np.cumsum(seg,axis=2)*r_seg)[:,:,:,None]-I*r_tap
        if np.min(Vnew)<36: raise ValueError('48 V distribution below minimum numerical range')
        if np.max(np.abs(Vnew-V))<1e-10: break
        V=Vnew
    endpoint_out=48.*seg[:,:,0]
    end_input=endpoint_out/.98
    # Each converter draws half the demanded power in its half-leaf.
    hvloss_ohm=2*routes['branch_m']*RHO/2.5e-6+4*.00015
    root_ohm=8*RHO/120e-6+.0006
    Vfan=1000.
    for _ in range(15):
        Ibranch=2*(end_input/2)/(Vfan+np.sqrt(Vfan**2-4*hvloss_ohm*(end_input/2)))
        Vfan=1000.-2*Ibranch.sum()*root_ohm
    demand=1000.*2*Ibranch.sum()+noncustomer_W
    def gen(dc):
        tap=dc**2*2*routes['cassette_tap_m']*RHO/(100*voltage**2*8e-6)
        split_in=40*(dc/(40*voltage))**2*routes['split_input_loop_ohm']
        string=routes['cell_string']
        current=dc/(500*voltage)
        in_plane=500*current**2*string['internal_string_ohm']+100*(5*current)**2*string['cassette_collector_loop_ohm']
        protection=500*(current*string['fuse_and_blocking_drop_V']+current**2*string['fuse_resistance_ohm'])
        available=dc-tap-split_in-in_plane-protection
        mppt=available*.024
        hv=available-mppt
        split_out=40*(hv/40000)**2*routes['split_output_loop_ohm']
        hv-=split_out
        trunk=4*(hv/4000)**2*2*routes['wing_trunk_m']*RHO/30e-6
        return hv-trunk,tap,mppt,trunk,split_in+split_out,in_plane,protection
    dc=brentq(lambda x:gen(x)[0]-demand, 0., 240000.)
    _,gwire,mppt,trunk,station_heat,in_plane,protection=gen(dc)
    gwire+=in_plane+protection
    # Deposit per-row cable heat locally; branch/connector loss at endpoint
    # clamps, downlead loss on local rack heat spreaders.
    tile_heat=power + I**2*r_tap + (seg**2*r_seg)[:,:,:,None]/3
    tile_heat[:,:,0,:]+=(seg[:,:,0]**2*r_drop)[:,:,None]/3
    tile_heat=tile_heat.transpose(0,2,1,3).reshape(2,13,6).ravel()
    end_loss=end_input-endpoint_out
    end_heat=(end_loss/2+Ibranch**2*hvloss_ohm)
    root_loss=(2*Ibranch.sum())**2*root_ohm
    hv_loss=2*float(np.sum(Ibranch**2))*hvloss_ohm
    dc_loss=float(dc-(noncustomer_W+tile_heat.sum()+end_heat.sum()*2+root_loss+gwire+trunk+mppt+station_heat))
    assert abs(dc_loss)<1e-5, dc_loss
    # Map 4 converters per leaf into geometry order y=1.54,2.56 and z=-,+.
    end_heat=np.repeat(end_heat[:,None,:],2,axis=1).ravel()
    return dict(dc=dc,bus=demand,tile_heat=tile_heat,endpoint_heat=end_heat,mppt=mppt,station_heat=station_heat,root_loss=root_loss,
                DCloss=dc_loss,in_plane=in_plane,protection=protection,gen_wires=gwire+trunk,hv_loss=hv_loss,drop_loss=float((seg[:,:,0]**2*r_drop).sum()),
                trunk_loss=float((seg**2*r_seg).sum()),tap_loss=float((I**2*r_tap).sum()),
                min_voltage=float(V.min()),max_tap_A=float(I.max()),max_trunk_A=float(seg.max()),
                max_converter_W=float(end_input.max()/2),max_downlead_A=float(seg.max()/2))


def service(rad, hotel, prop, volts, gross_peak, request, routes):
    # Temperature-controlled dispatch keeps the hottest component below its
    # stated operating limit. A radial profile of tile loads is sent to each POL.
    ids=rad.kind
    rack=ids['rack']
    def solve(p):
        line=load_flow(p,hotel,volts,routes)
        w=np.zeros(len(rad.area))
        w[ids['PV']]=(line['gen_wires']-line['dc'])/len(ids['PV'])
        w[rack]=line['tile_heat']
        w[ids['MPPT']]=(line['mppt']+line['station_heat'])/len(ids['MPPT'])
        w[ids['endpoint']]=line['endpoint_heat']
        w[ids['pod']]=prop['waste_W']/8
        t,r=rad.solve(w)
        junction=t[rack]+p/64*RTIM
        # Heat per endpoint is divided by 1 m². Resistances are K/(W/m²).
        end=t[ids['endpoint']]+line['endpoint_heat']*REND
        mp=t[ids['MPPT']]+line['mppt']/40*RMPPT
        return line,t,junction,end,mp,r
    # Use block-temperature feedback to spread remaining work into cooler sites.
    p=np.full(len(rack),request/len(rack))
    uniform_peak=float(solve(p)[2].max())
    for _ in range(120):
        l,t,j,end,mp,r=solve(p)
        # Relative thermal capacity from current temperatures. Use a conservative
        # positive slope bound (0.16 K/W) and cap per die at 12 W (ASSUMPTION).
        ceiling=np.clip(p+(358.5-j)/.16,0.,64*12.)
        global_limit=min(1.,(gross_peak/l['dc']), 1.-max(0.,end.max()-349.)/130.,
                         1.-max(0.,mp.max()-349.)/130.)
        target=min(request,ceiling.sum(),p.sum()*global_limit)
        if target<1: p[:]=0.;break
        if global_limit==1 and ceiling.sum()>=request:
            # Fill the coolest sites while keeping margins roughly even.
            scale=brentq(lambda k:np.minimum(ceiling,k).sum()-request,0,1000) if ceiling.sum()>request+1e-8 else 1000.
            pp=np.minimum(ceiling,scale)
        else:
            pp=ceiling*target/ceiling.sum() if ceiling.sum() else np.zeros(len(p))
        if np.max(abs(pp-p))<1e-5:break
        p=.35*pp+.65*p
    l,t,j,end,mp,r=solve(p)
    # In case regulator/fin caps dictated less global power than local tile caps,
    # explicitly bisect on scale to guarantee every bound for the chosen map.
    def excess(scale):
        y,temp,jj,ee,mm,_=solve(p*scale)
        return max((y['dc']-gross_peak)/1000.,jj.max()-360,ee.max()-350,mm.max()-350,
                   (y['max_converter_W']-25000.)/1000.)
    if excess(1)>1e-6:
        if excess(0)>0:
            p[:]=0
        else:
            p*=brentq(excess,0,1)
        l,t,j,end,mp,r=solve(p)
    if t[ids['PV']].max()>413. and p.sum()>0:
        # Shedding electrical load further heats the PV. Isolate service and
        # evaluate the open-circuit survival temperature in the fault ledger.
        p[:]=0.
        l,t,j,end,mp,r=solve(p)
    return dict(rail_W=float(p.sum()), uniform_trial_max_junction_K=uniform_peak,
                tile_rail_W=p.tolist(),peak_die_W=float(p.max()/64),lowest_die_W=float(p.min()/64),
                peak_junction_K=float(j.max()),peak_plate_K=float(t[rack].max()),mean_plate_K=float(t[rack].mean()),
                peak_PV_K=float(t[ids['PV']].max()),peak_MPPT_K=float(mp.max()),peak_endpoint_K=float(end.max()),
                pod_skin_max_K=float(t[ids['pod']].max()),fin_view_sky_two_faces_min_by_type={k:float(2*rad.sky[i].min()) for k,i in ids.items()},
                radiative_residual_W=r,electrical_residual_W=l['DCloss'],gross_W=l['dc'],bus_W=l['bus'],
                MPPT_loss_W=l['mppt'],cell_interconnect_loss_W=l['in_plane'],cell_terminal_protection_loss_W=l['protection'],
                string_current_A=l['dc']/(500*volts),split_station_leads_W=l['station_heat'],generator_wires_W=l['gen_wires'],feeder_loss_W=l['root_loss'],
                fanout_loss_W=l['hv_loss'],downlead_loss_W=l['drop_loss'],leaf_trunk_loss_W=l['trunk_loss'],
                tile_tap_loss_W=l['tap_loss'],min_tile_input_V=l['min_voltage'],max_tile_input_A=l['max_tap_A'],
                max_downlead_A=l['max_downlead_A'],max_trunk_A=l['max_trunk_A'],max_converter_input_W=l['max_converter_W'],
                endpoint_and_fanout_heat_W=l['endpoint_heat'].tolist(),tile_and_distribution_heat_W=float(l['tile_heat'].sum()),
                max_gross_at_owner_MPP_W=gross_peak,house_and_prop_bus_W=hotel)


def spreader_resistance(length, width, source_x, source_y, sheet, step, pad=None):
    """Neumann sheet with uniform heat rejection and a one-watt rectangular source.

    A hotter patch emits more in flight. Forcing even heat rejection is the
    conservative isolated-plate redistribution test with a uniform environment.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    nx,ny=round(length/step),round(width/step)
    dx,dy=length/nx,width/ny
    x=(np.arange(nx)+.5)*dx-length/2
    y=(np.arange(ny)+.5)*dy-width/2
    xx,yy=np.meshgrid(x,y,indexing='ij')
    k=np.full((nx,ny),sheet)
    if pad:
        k+=(abs(xx)<pad[0]/2)*(abs(yy)<pad[1]/2)*pad[2]
    n=nx*ny
    nodes=np.arange(n).reshape(nx,ny)
    rows=[];cols=[];vals=[]
    for u,v,shape in [(nodes[:-1,:],nodes[1:,:],dy/dx),(nodes[:,:-1],nodes[:,1:],dx/dy)]:
        a=u.ravel();b=v.ravel()
        kk=k.ravel();g=2/(1/kk[a]+1/kk[b])*shape
        rows.extend([a,b,a,b]);cols.extend([a,b,b,a]);vals.extend([g,g,-g,-g])
    lap=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr()
    hot=((abs(xx)<=source_x/2)&(abs(yy)<=source_y/2)).ravel().astype(float)
    heat=hot/hot.sum()-1./n
    z=np.append(spsolve(lap[:-1,:-1],heat[:-1]),0.)
    return float(z.max()-z.mean())


def cell_spreading_resistance(step):
    """Maximum minus mean K/W on 60-mm Si die, four actual 0.9 x 3.2 mm rear contact lands."""
    from scipy.sparse import diags,kron,eye
    from scipy.sparse.linalg import spsolve
    n=round(.060/step)
    axis=(np.arange(n)+.5)*step-.030
    xx,yy=np.meshgrid(axis,axis,indexing='ij')
    heat=np.zeros_like(xx)
    for x in [-.022,-.020]:
        for y in [-.014,.014]:
            dx=np.maximum(0.,np.minimum(xx+step/2,x+.00045)-np.maximum(xx-step/2,x-.00045))
            dy=np.maximum(0.,np.minimum(yy+step/2,y+.0016)-np.maximum(yy-step/2,y-.0016))
            heat+=dx*dy
    diagonal=np.full(n,2.);diagonal[[0,-1]]=1.
    L=diags([-np.ones(n-1),diagonal,-np.ones(n-1)],[-1,0,1])
    lap=(kron(eye(n),L)+kron(L,eye(n))).tocsr()*.000060*80
    rhs=(heat/heat.sum()-1/n**2).ravel()
    z=np.append(spsolve(lap[:-1,:-1],rhs[:-1]),0.)
    return float(z.max()-z.mean())
