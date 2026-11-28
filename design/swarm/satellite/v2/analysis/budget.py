"""Clear-sun concept operating point. SI throughout except explicitly labelled drawing gauges."""
from pathlib import Path
from collections import defaultdict
import importlib.util, math, json, sys
import numpy as np
from scipy.constants import Stefan_Boltzmann as SIGMA, astronomical_unit, g as GRAV
from scipy.linalg import lu_factor,lu_solve
from scipy.stats import qmc
from scipy.optimize import brentq
BASE=Path(__file__).resolve().parents[1]; OUT=BASE/'out'; DESIGN=BASE.parents[2]
def load(name):return json.loads((OUT/name).read_text())
model=load('assembly.json'); P=model['parts']; A=model['assemblies'];root=model['root']
def save(name,data):(OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
legacy=BASE.parent/'analysis/radiation.py'
spec=importlib.util.spec_from_file_location('legacy_radiation',legacy);rad=importlib.util.module_from_spec(spec);spec.loader.exec_module(rad)
swx=json.loads((DESIGN/'review1127/swx/collector.json').read_text())['reference']
S=swx['solar_W_m2'];hotel=swx['hotel_W'];AL=4.2e-8;CU=2.7e-8
def xf(instance):return np.vstack([instance['transform_mm'],[0,0,0,1]])
def entry(name,key):return next(i for i in A[name] if i['id']==key)
def byprefix(name,prefix):return [i for i in A[name] if i['id'].startswith(prefix)]
def drawn_length(name,area_mm2):return P[name]['volume_mm3']/area_mm2/1000
def mass():
    rows=defaultdict(lambda:dict(wet_kg=0.,drawing_kg=0.,propellant_kg=0.))
    for p in P.values():
        bucket=rows[p['subsystem']];m=p['count']*p['unit_mass_kg'];bucket['wet_kg']+=m
        bucket['drawing_kg']+=p['count']*p['drawing_volume_mm3']*1e-9*p['density_kg_m3']
        if p['material']=='Mg':bucket['propellant_kg']+=m
    # In the web model white external fins use a substrate material slot. Pay for the
    # separate thin finish in procurement even where a discrete film is absent in STEP.
    # 30 um exterior treatment follows the predecessor pod film; optical performance
    # at that gauge is a v2 assumption. Rack paint is explicitly modeled on both faces.
    finish_areas={'Power conversion and harness':2*20*1.15*.55,
                  'Host power distribution':2*2*1.7*1.85,
                  'Magnesium propulsion':2*8*1.1*.595,
                  'Bus thermal control':2*2*1.42*.735}
    for label,vals in rows.items():
        vals['finish_provision_kg']=finish_areas.get(label,0)*.000030*2500
        vals['drawing_kg']+=vals['finish_provision_kg']
    for vals in rows.values():
        vals['dry_kg']=vals['wet_kg']-vals['propellant_kg'];vals['difference_pct']=100*(vals['wet_kg']/vals['drawing_kg']-1)
    wet=sum(d['wet_kg'] for d in rows.values()); stock=sum(d['drawing_kg'] for d in rows.values());fuel=sum(d['propellant_kg'] for d in rows.values())
    benchmark=2500.836+(fuel-64)
    return dict(equal_fill_ROUND1_procurement_kg=benchmark,equal_fill_difference_pct=100*(wet/benchmark-1),by_subsystem=rows,wet_kg=wet,dry_kg=wet-fuel,propellant_kg=fuel,drawing_kg=stock,difference_pct=(wet/stock-1)*100)

class Enclosure:
    """Two-sided diffuse grey rectangles. Ray locations are derived from the installed STEP tree."""
    def __init__(self,power,blocked=0.,aged=False):
        q=[]
        def add(name,kind,m,wh,style,incidence=None):
            xy=np.array(wh)/2000;c=m[:3,3]/1000;u=m[:3,0];v=m[:3,1];n=np.cross(u,v)
            mu=min(1,abs(n[2])+math.sin(math.radians(2.42))) if incidence is None else incidence
            eps,alpha,occ=style
            if aged:alpha=min(1,alpha+.06);eps*=.90;occ+=.08
            q.append((name,kind,c,u,v,n,xy,4*xy.prod(),eps,alpha,occ,mu))
        for i in A[root]:
            n=i['id'];m=xf(i);definition=i['definition']
            if n.startswith('wing') and definition.startswith('Roll-out'):
                for el in A[definition]:
                    if el['id'].startswith('cassette-'):
                        add(n+'/'+el['id'],'PV',m@xf(el),(5000,1250),(.845,.86,.08),abs(m[2,2]))
                    if el['id'].startswith('tracker'):
                        add(n+'/'+el['id'],'MPPT',m@xf(el),(1150,550),(.88,.10,.08))
            if definition.startswith('Six-column'):
                for el in byprefix(definition,'tile-'):
                    add(n+'/'+el['id'],'tile',m@xf(el),(998,998),(.88,.10,.16+blocked))
            if definition.startswith('Protected bus and'):
                add(n,'endpoint',m,(1700,1850),(.88,.10,.09))
            if definition.startswith('Gimballed'):
                for el in byprefix(definition,'petal'):
                    add(n+'/'+el['id'],'petal',m@xf(el),(1100,595),(.80,.16,.14),math.sin(math.radians(50)))
            if definition=='Two-axis steering vane':
                add(n,'vane',m,(3000,3000),(.41,.18,.02))
            if n=='bus':
                for el in byprefix(definition,'skin'):
                    add(el['id'],'bus',m@xf(el),(1420,735),(.85,.13,.15))
        names,kinds,c,u,v,n,half,area,eps,alpha,occ,mu=zip(*q)
        self.names=list(names);self.k=np.array(kinds);self.idx={k:np.flatnonzero(self.k==k) for k in set(kinds)}
        area,self.eps,alpha,occ,mu=map(np.array,(area,eps,alpha,occ,mu));self.area=area
        sample=qmc.Sobol(5,scramble=True,seed=412).random_base2(power)
        rays=np.column_stack((sample[:,:2],np.sqrt(sample[:,2])*np.cos(2*np.pi*sample[:,3]),np.sqrt(sample[:,2])*np.sin(2*np.pi*sample[:,3]),np.sqrt(1-sample[:,2])*np.where(sample[:,4]<.5,-1.,1.)))
        # Legacy nearest-hit kernel, one independent local B-rep face per zone.
        N=len(q)
        raw=rad.trace(*map(np.array,(c,u,v,n,half)),np.ones((N,2),int),np.arange(N),rays,N)
        self.view=(raw+raw.T)/(1/area[:,None]+1/area[None,:])/area[:,None]
        self.view[np.diag_indices(N)]+=occ
        self.sky=1-self.view.sum(axis=1)
        if self.sky.min()<0:raise ValueError('negative sky fraction')
        self.absorbed=area*S*mu*alpha;self.lu=lu_factor(np.eye(N)-self.view)
        self.solar_W=area*S*mu
    def solve(self,local):
        heat=self.absorbed+local;q=heat/(2*self.area)
        j=lu_solve(self.lu,q)
        t=((q/self.eps+j-q)/SIGMA)**.25
        return t,j

def network(gross,volts,pod_W,loadmap=None):
    """Losses from RMS branch currents, hot conductor resistivity and drawn lengths."""
    I=gross/(500*volts);cassI=5*I
    # 319 intercell bridges and three longer row returns per 320-cell string; diode allowance per string.
    string=500*I**2*(319*.011*CU/(2*.06e-6)+3*.0625*CU/(4*.06e-6)) + 500*I*.42
    # Full current over entire rear collector gives an upper bound on its distributed loss.
    string+=100*2*cassI**2*1.248*CU/(7*.3e-6)
    taps=20*sum(2*(k*cassI)**2*l*CU/(math.pi*.0025**2) for k,l in enumerate([1.25]*4+[.64],1))
    taps+=20*2*(5*cassI)**2*.95*CU/(math.pi*.002**2)
    mppt=(gross-string-taps)*.024
    trunkI=(gross-string-taps-mppt)/4000
    wing=4*2*sum((trunkI*k/5)**2*5*AL/(math.pi*.0033**2) for k in range(1,6))
    for n in P:
        if n.startswith('Wing flex loom') and not n.endswith('sleeve'):wing+=trunkI**2*drawn_length(n,math.pi*3.3**2)*AL/(math.pi*.0033**2)
    bus=gross-string-taps-mppt-wing
    atroot=bus-hotel-2*pod_W
    feed=0
    for n in P:
        if n.startswith('Protected feeder') and not n.endswith('jacket'):
            feed+=(atroot/2000)**2*(drawn_length(n,math.pi*25)*AL/(math.pi*.005**2)+.0003)
    endpoint=(atroot-feed)*.02;out=atroot-feed-endpoint
    # Worst of twelve parallel column feeders; each of the sixteen taps sheds its load along the rail.
    colI=out/(96*12);railA=math.pi*.0055**2
    leaf=12*2*sum((colI*k/16)**2*AL/railA for k in range(1,17))
    leaf+=12*2*colI**2*6.6*AL/(math.pi*.006**2)
    # Bound nonuniform tile dispatch and the signed spring fingers, board traces and POL inputs.
    leaf*=1.55
    leaf+=out*.003
    pol=(out-leaf)*.045
    rail=out-leaf-pol
    return dict(cell_DC_W=gross,PV_string_loss_W=string,collector_cabling_W=taps,MPPT_loss_W=mppt,
        wing_HV_loss_W=wing,bus_W=bus,hotel_W=hotel,pods_W=2*pod_W,protected_feeder_W=feed,endpoint_loss_W=endpoint,
        leaf_distribution_W=leaf,POL_loss_W=pol,rail_W=rail,rail_voltage_V=96,feeder_voltage_V=1000)

def operation(env,pod_W,target):
    idx=env.idx;tiles=idx['tile'];pv=idx['PV'];n=len(tiles);w=np.full(n,target/n);tempPV=400.
    # ASSUMPTION contact stack and radial spreading. Square land area converted to equivalent radius.
    R=.50+.0002/(3*.024**2)+.0012/(380*.024**2)+math.log(.070/(.034/math.sqrt(math.pi)))/(2*math.pi*160*.0014)+.06
    for iteration in range(80):
        volts=320*.51*(1-.00405*(tempPV-298.15))*.98
        def line(x):return network(x,volts,pod_W)
        gross=brentq(lambda x:line(x)['rail_W']-target,10000,220000)
        power=line(gross);q=np.zeros(len(env.k))
        q[pv]=(-gross+power['PV_string_loss_W']+power['collector_cabling_W']+power['wing_HV_loss_W'])/len(pv)
        q[idx['MPPT']]=power['MPPT_loss_W']/len(idx['MPPT'])
        q[idx['endpoint']]=(power['endpoint_loss_W']+power['protected_feeder_W'])/len(idx['endpoint'])
        q[tiles]=w*(1+(power['leaf_distribution_W']+power['POL_loss_W'])/target)
        q[idx['bus']]=hotel/2
        q[idx['petal']]=pod_W*(.82 if pod_W>=1200 else 1)/4
        temp,j=env.solve(q);T= temp[tiles]+w/64*R
        # Transfer work from warmer to cooler tiles. Clamp each silicon package at 12 W.
        def allocation(level):return np.clip(w+8*(level-T),0,64*12.)
        mean=brentq(lambda level:allocation(level).sum()-target,150,650)
        nw=allocation(mean)
        diff=max(abs(nw-w));w=.45*nw+.55*w;tempPV=float(temp[pv].max())
        if diff<.001:break
    mpp=env.solar_W[pv]*.174*.9216*.965*swx['retention']*(1-.0036*(temp[pv]-298.15))
    # Current ceiling, lot mismatch and unmodelled manufacturing defects are explicit power allowances.
    capacity=network(float(mpp.sum()*.92),volts,pod_W)
    radrows=[]
    for k in ('tile','MPPT','endpoint','petal','bus'):
        for i in idx[k]:
            radrows.append(dict(id=env.names[i],family=k,generated_W=float(q[i]),absorbed_solar_W=float(env.absorbed[i]),
                escaping_to_sky_W=float(2*env.area[i]*j[i]*env.sky[i]),net_radiated_W=float(2*env.area[i]*(j[i]-env.view[i]@j)),surface_K=float(temp[i])))
    # Temperature rises are separated into package/fin and PPU/pipe contact drops.
    mppt=float(temp[idx['MPPT']].max()+q[idx['MPPT']].max()*.046)
    endpoint=float(temp[idx['endpoint']].max()+q[idx['endpoint']].max()*.018)
    hotSi=tempPV+3.5 # ASSUMPTION hot-tab rise, wider and shorter bridge vs predecessor.
    sheet=160*.0016+650*.003
    fin_spread=q[idx['petal']].max()/(1.1*.595)*(.24**2+.414**2)/(2*sheet)
    ppu=float(temp[idx['petal']].max()+80*(.091/(4*650*.058*.009)+.06)+fin_spread+2)
    head_peak=float(temp[idx['petal']].max()+fin_spread+2+max(0,4*q[idx['petal']].max()-80)*(.52/(4*650*.075*.012)+.03))
    busT=float(temp[idx['bus']].max()+hotel/(6/(.15/(650*.302*.006)+.05+.035)))
    chip=float(T.max())
    margins=dict(package_K=360-chip,PV_contact_K=413-hotSi,MPPT_case_K=350-mppt,endpoint_case_K=350-endpoint,PPU_K=410-ppu,head_K=720-head_peak,deck_K=410-busT)
    losskeys=['PV_string_loss_W','collector_cabling_W','MPPT_loss_W','wing_HV_loss_W','hotel_W','pods_W','protected_feeder_W','endpoint_loss_W','leaf_distribution_W','POL_loss_W','rail_W']
    return dict(power=power,PV_projected_m2=float(env.solar_W[pv].sum()/S),incident_PV_W=float(env.solar_W[pv].sum()),
        PV_MPP_W=float(mpp.sum()),derated_rail_capacity_W=capacity['rail_W'],electrical_margin_W=capacity['rail_W']-target,
        electrical_residual_W=gross-sum(power[k] for k in losskeys),temperature_margins_K=margins,
        pod_fin_spreading_drop_K=fin_spread,head_case_peak_K=head_peak,deck_installed_W_K=6/(.15/(650*.302*.006)+.05+.035),junction_peak_K=chip,PV_contact_peak_K=hotSi,mppt_case_K=mppt,endpoint_case_K=endpoint,PPU_case_K=ppu,deck_K=busT,
        tile_peak_package_W=float(w.max()/64),tile_min_package_W=float(w.min()/64),package_to_emitter_K_W=R,
        whole_vehicle_radiative_residual_W=float((2*env.area*j*env.sky).sum()-(env.absorbed+q).sum()),
        tile_W=w.tolist(),radiators=radrows)

def summarize(data):
    n=data['nominal'];b=data['full_burn'];m=data['mass'];p=data['propellant'];f=data['feed'];pow=n['power']
    minmargin=min(min(x['temperature_margins_K'].values()) for x in [n,b])
    lines=['# Collector v2 operating budget','',
        f"Four wings collect sunlight for a computer that uses 100 kW. With full magnesium cartridges the pair weighs {m['wet_kg']:,.1f} kg. In clear sunlight the model leaves {n['electrical_margin_W']/1000:.1f} kW of spare electrical capacity. The smallest temperature reserve across hot standby and firing is {minmargin:.1f} K. These figures describe a proposed spacecraft at 0.65 AU.",'',
        '## Mass','', '| Installed system | CAD wet kg | Drawing stock kg | Dry kg | Difference |','|---|---:|---:|---:|---:|']
    for k,v in m['by_subsystem'].items():lines.append(f"| {k} | {v['wet_kg']:.3f} | {v['drawing_kg']:.3f} | {v['dry_kg']:.3f} | {v['difference_pct']:+.3f}% |")
    lines+=['',f"Total dry mass is {m['dry_kg']:.3f} kg. Reopened solid volume times material density differs from the independent nominal-gauge drawing calculation by {m['difference_pct']:+.4f}%. The drawing estimate uses areas, drilled sections, developed lengths and stock densities, plus {sum(v['finish_provision_kg'] for v in m['by_subsystem'].values()):.2f} kg of 30 µm exterior fin/skin finish represented by surface materials in CAD. The two rack coatings are explicit solids. The flight calculation charges the larger wet figure. At the same Mg fill the independent Round 1 procurement comparison is {m['equal_fill_ROUND1_procurement_kg']:.3f} kg. The v2 B-rep total differs by {m['equal_fill_difference_pct']:+.3f}%. The v2 masses are geometry-based concept estimates. The proposed 96 V host has 192 tiles.",'',
        '## Electrical dispatch','','| Meter | Hot standby kW | Firing kW |','|---|---:|---:|']
    for k in pow:
        if k.endswith('_W'):lines.append(f"| {k.removesuffix('_W').replace('_',' ')} | {pow[k]/1000:.3f} | {b['power'][k]/1000:.3f} |")
    lines+=['',f"The deployed wings intercept {n['incident_PV_W']/1e6:.3f} MW. Their temperature-dependent maximum is {n['PV_MPP_W']/1000:.2f} kW before wiring. Dispatch uses {pow['cell_DC_W']/1000:.2f} kW at the cells and {pow['bus_W']/1000:.2f} kW at the bus. The rail-capacity screen includes an 8% production allowance.",'',
        '## Heat','','| Location | Hot standby margin K | Full-burn margin K |','|---|---:|---:|']
    for k,v in n['temperature_margins_K'].items():lines.append(f"| {k.removesuffix('_K').replace('_',' ')} | {v:.2f} | {b['temperature_margins_K'][k]:.2f} |")
    lines+=['',f"Each compute package has a {n['package_to_emitter_K_W']:.3f} K/W path through its lid, interface, copper landing and cold plate. A model of both radiating faces allocates work to cooler tiles. Round 1 recorded 0.67 K under its limiting PV case. The v2 model also includes infrared exchange with the wings, hotter contact tabs, converter spreading and the equipment decks.",'',
        '| Radiating family at full burn | Surfaces | Locally generated kW | Net emitted kW incl. absorbed sunlight | Surface range K |','|---|---:|---:|---:|---:|']
    for k in ('tile','MPPT','endpoint','petal','bus'):
        r=[row for row in b['radiators'] if row['family']==k]
        lines.append(f"| {k} | {len(r)} | {sum(x['generated_W'] for x in r)/1000:.3f} | {sum(x['net_radiated_W'] for x in r)/1000:.3f} | {min(x['surface_K'] for x in r):.1f}–{max(x['surface_K'] for x in r):.1f} |")
    lines+=['',f"The rigid hot duct turns with its cartridge. The heater needs {f['hot_feed_W']:.1f} W against {f['available_heater_W']:.0f} W installed per pod. The gas-flow screen gives {f['capacity_mg_s']:.2f} mg/s against {f['required_mg_s']:.2f} mg/s required. The processor's four graphite paths supply {f['PPU_path_W_K']:.2f} W/K to the pipe saddles. Hot-vacuum flow, spreading, emissivity and contact conductance remain hardware tests.",'',
        '## Propellant','',f"Two 40 kg billets provide {p['usable_Mg_kg']:.1f} kg usable magnesium. At {p['grown_wet_kg']:.1f} kg including growth, the rocket equation gives {p['available_m_s']:.2f} m/s. The worst sampled clear-lane plan uses {p['required_m_s']:.2f} m/s and leaves {p['margin_m_s']:.2f} m/s. A retained aged slot at the SWX reference demand of 380.39 m/s falls outside this budget.",'',
        '## Evidence and assumptions','',*['- '+t for t in data['basis']],'',
        'Individual radiator records, signed energy-balance residuals, thermal fault cases and the five orbit cases are in [budget.json](budget.json). Native parts and their densities are in [assembly.json](assembly.json).']
    return '\n'.join(lines)+'\n'
def produce():
    from mechanics import measurements,feed,flight
    m=mass();geo=measurements();en=Enclosure(11)
    nom=operation(en,650,100000);burn=operation(en,1200,100000)
    coarse=operation(Enclosure(10),1200,100000)
    fault=operation(Enclosure(10,blocked=.12,aged=True),650,75000)
    f=feed();prop=flight(max(m['wet_kg'],m['drawing_kg']),m['propellant_kg'],geo)
    data=dict(configuration='V2 engineering scenario, deployed 41 degrees, clear Sun at 0.65 AU, 96 V host',
        step_sha256=model['step_sha256'],mass=m,geometry=geo,feed=f,propellant=prop,nominal=nom,full_burn=burn,
        fault=dict(aged_and_extra_obstruction_trial_rail_W=75000,minimum_thermal_margin_K=min(fault['temperature_margins_K'].values()),
        electrical_margin_W=fault['electrical_margin_W'],admitted=bool(min(fault['temperature_margins_K'].values())>5 and fault['electrical_margin_W']>=0),
        failed_two_petals='Inhibit affected head. No two-petal impulse credit.',failed_card='Isolate failed card; other tiles can absorb the four-package load under the 12 W per-site ceiling.'),
        half_ray_sample_margin_difference_K={k:coarse['temperature_margins_K'][k]-v for k,v in burn['temperature_margins_K'].items()},
        basis=['PLAN, Two walk-in exhibits and SWX standard industrial case supply 625 m², 52.10 m span, the 0.65 AU solar field, 320-cell strings, 100 kW rails and the 1 kV link. SWX collector.py supplies silicon efficiency, temperature coefficient, storage retention, conversion efficiencies and hot aluminium resistivity.',
        'ROUND1 and satellite/cad supply the contact geometries, physical cell gauges, densities, 125 N m joint case, Moser Mg pressure, heat balance, wheel speed limit, specific impulse and 18% flight mass growth. The 96 V alternative is discussed in SWX. The nominal 48 V reference has a separate historical ledger.',
        'ASSUMPTION — v2 dimensions, 41° cant, allowed trim ±4°, 192 tiles, conductor areas, applied finishes, electronics composition and battery homogenization, 8% electrical contingency, 80 kg of Mg and all quoted stock strengths are design inputs. Material volume is charged once per named STEP part. Film and board faces have physical gauge.',
        'ASSUMPTION — hot electrical metal properties, 0.42 V series protection, conductor allocation, diode/contact loss, 650 W standby heater per head, 1.2 kW inclusive hot firing power, 18% wall-to-jet conversion, flow de-rating, ceramic k=2.5 and axial graphite k=650 W/(m K) require tests.',
        'ASSUMPTION — coating absorptance/emittance, blocked sky, 2.42° grazing solar error, conservative 50° pod incidence, isothermal two-phase chambers, die-lid resistance, finite copper contact, aged/fault coefficients and pressure-centre calibration require hardware qualification. Room-temperature board-level performance and useful operations per joule are open.',
        'Solar and power reference: design/review1127/swx/collector.json. Radiation sampling: design/swarm/satellite/analysis/radiation.py. Prescribed-orbit daily forcing and 20-year window: design/swarm/collector/calcs/r3_orbit.py. Geometry and reference thermal failures: design/swarm/satellite/review/ROUND1.md.'])
    save('budget.json',data);(OUT/'budget.md').write_text(summarize(data))
    return data
if __name__=='__main__':produce()
