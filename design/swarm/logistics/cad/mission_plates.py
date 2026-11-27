"""R2 trajectory propagation and conditional program plates, using LOG state vectors."""
from plates import *
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from datetime import date,timedelta
def trajectories():
    knot=np.load(LOG/'calcs/de440s_knots.npz')
    eph={n:CubicHermiteSpline(knot['jd'],knot[n][:,:3],knot[n][:,3:]*86400) for n in ('earth','mercury','venus')}
    legs=[];err=[]
    # Match the LOG heliocentric GM rather than mixing coordinate conventions.
    model=(LOG/'calcs/trajectories.py').read_text()
    mu=float(re.search(r'^MU=(\S+)',model,re.M)[1]);au=float(re.search(r'^AU=(\S+)',model,re.M)[1])
    for leg in TRAJ['legs']:
        xyz=np.r_[leg['initial_position_km'],leg['initial_velocity_kms']]
        dt=(leg['end_JD_TDB']-leg['start_JD_TDB'])*86400
        r=solve_ivp(lambda t,y:np.r_[y[3:],-mu*y[:3]/np.linalg.norm(y[:3])**3],(0,dt),xyz,method='DOP853',rtol=1e-12,atol=1e-9,t_eval=np.linspace(0,dt,360))
        assert r.success
        err.append(float(np.linalg.norm(r.y[:3,-1]-eph[leg['destination']](leg['end_JD_TDB']))))
        legs.append(r.y[:3].T)
    assert max(err)<.02,err
    # Place the exact Earth departure radius to the right. View plane is the
    # instantaneous Earth orbital plane on the first departure date.
    t=TRAJ['depart_JD'];ex=eph['earth'](t);ex/=np.linalg.norm(ex)
    ez=np.cross(ex,eph['earth'](t,1));ez/=np.linalg.norm(ez);ey=np.cross(ez,ex)
    def proj(a):return np.asarray(a)@np.array([ex,ey]).T/au
    return ([proj(a) for a in legs],{n:proj(eph[n](np.linspace(t,t+days,440))) for n,days in [('earth',366),('venus',226),('mercury',89)]},err)
def trajectory_plate():
    arcs,orbits,err=trajectories()
    im,d=plate(10,'','Earth to Mercury via Venus','The selected 2056 trajectory uses two heliocentric Lambert arcs and a Venus gravity assist. The Moon receives its own freight separately.')
    cx,cy,unit=562,530,286
    def pix(a):return [(cx+unit*x,cy-unit*y) for x,y in a]
    for key,path in orbits.items():line(d,pix(path),{'earth':'#66838e','venus':'#958d76','mercury':'#80988e'}[key],2)
    for i,a in enumerate(arcs):
        u=pix(a);col=(TEAL,GOLD)[i];line(d,u,col,4)
        for j in (110,255):
            tip=np.array(u[j]);v=tip-np.array(u[j-2]);v/=np.linalg.norm(v);norm=np.array([-v[1],v[0]])
            d.polygon([tuple(tip+v*6),tuple(tip-v*9+norm*5),tuple(tip-v*9-norm*5)],fill=col)
    labels=[(arcs[0][0],'Earth departure',TRAJ['departure'],(885,477)),(arcs[0][-1],'Venus flyby',TRAJ['venus_epoch'],(85,265)),(arcs[1][-1],'Mercury capture',TRAJ['arrival'],(87,710))]
    for c,t,dt,(x,y) in labels:
        pt=pix([c])[0];xx=x-8 if x>750 else x+205
        line(d,[pt,(xx,y+13)],DIM);d.ellipse((pt[0]-6,pt[1]-6,pt[0]+6,pt[1]+6),fill=INK)
        txt(d,(x,y),t,26,INK,'bold');txt(d,(x,y+36),dt,17,TEAL,'mono')
    d.ellipse((cx-7,cy-7,cx+7,cy+7),fill=GOLD);txt(d,(cx+13,cy-13),'Sun',21,GOLD,'bold')
    line(d,[(80,818),(80+unit/4,818)],TEAL,3);txt(d,(80,830),'0.25 AU',16,TEAL,'mono')
    d.rounded_rectangle((827,654,1088,823),radius=5,fill=BG,outline=RULE,width=1)
    txt(d,(843,670),'LUNAR FREIGHT',15,TEAL,'mono')
    for xx,rad,col in [(862,7,TEAL),(1042,4,INK)]:d.ellipse((xx-rad,724-rad,xx+rad,724+rad),fill=col)
    line(d,[(875,724),(1024,724)],DIM,2)
    d.polygon([(1031,724),(1019,719),(1019,729)],fill=TEAL)
    txt(d,(843,742),'Earth',17,MUTE);txt(d,(1015,742),'Moon',17,MUTE)
    txt(d,(843,783),'28 + 72 t  /  schematic',15,TEAL,'mono')
    line(d,[(1110,220),(1110,855)])
    info=[('Depart Earth orbit',f"{S['LEO_t']:,.1f} t departs the 400 km assembly orbit. Three hydrolox stages supply {SOL['departure_burn']['command_kms']:.2f} km/s."),
          ('Fly by Venus',f"Nominal periapsis altitude is {TRAJ['venus_pericenter_altitude_km']:.1f} km. Encounter tolerances and operational margin require analysis."),
          ('Capture, then descend',f"Three storable stages supply {SOL['capture']['command_kms']:.2f} km/s of capture. The lander waits {S['site']['wait_days']:.1f} days for the polar site."),
          ('Accept the workshop',f"Modeled landing is {S['landing']} at 85° N. The 24-hour commissioning test finishes {S['workcell_test']}.")]
    for i,(h,b) in enumerate(info,1):note(d,1147,240+(i-1)*147,i,h,b,685)
    band(d,[('Heliocentric flight',f"{TRAJ['time_days']:.1f} days"),('Mercury arrival excess',f"{TRAJ['arrival_vinf_kms']:.2f} km/s"),('Landing payload',f"{S['net_t']} t customer"),('As-flown receipts',f"{D['firm_receipts_kg']} kg" if isinstance(D['firm_receipts_kg'],(int,float)) else '0 kg')])
    footer(d,'Paths use LOG J2000 states projected onto Earth’s departure plane. Planet markers enlarged. Conditional trajectory.')
    save(im,'trajectory_map')
    (WORK/'map_check.json').write_text(json.dumps({'leg_endpoint_residual_km':err,'dates':[x[2] for x in labels]},indent=2))
def program_plate():
    im,d=plate(11,'','Three destinations share Earth launch infrastructure','Central scenario. The Moon receives two local consignments. Earth-orbit departures supply the Mercury workshops and the inner compute pair.')
    x0=67;y0=247
    cols=[(68,'PHASE'),(184,'WORK PACKAGE'),(870,'START'),(1021,'LAUNCHES'),(1239,'LANDED OR INSTALLED')]
    for x,t in cols:txt(d,(x,230),t,16,TEAL,'mono')
    work=['Refilling and Artemis lander tests','Lunar pilot and near-Earth compute','Lunar expansion and driver qualification','Independent Mercury workshop flights','Inner-lane generator and host pair','Engine electrical support']
    notes=['Development and qualification', '28 t Moon + 1 near-Earth article','72 t Moon expansion','4 × 10 t of customer equipment',f"{INNER['generator_installed_t']:.3f} t of generators + 2 hosts",'Open; no committed customer']
    for i,r in enumerate(D['phases']):
        y=273+i*56;line(d,[(67,y-6),(1854,y-6)])
        for (x,_),v in zip(cols,[f'{i:02d}',work[i],r['start_years'][1] or 'Open',r['incremental_project_launches'],notes[i]]):
            txt(d,(x,y),v,25,INK if x<1239 else MUTE,'bold' if x==184 else 'body')
    line(d,[(67,615),(1854,615)])
    txt(d,(67,638),'CONDITIONAL RECEIPTS',16,TEAL,'mono')
    txt(d,(68,696),'Earth orbit',30,INK,'bold')
    line(d,[(223,721),(300,721),(300,664),(350,664)],TEAL,2)
    line(d,[(300,721),(350,721)],TEAL,2)
    line(d,[(300,721),(300,768),(350,768)],TEAL,2)
    for y,dest,detail in [(664,'Moon','28 t pilot and 72 t expansion stay on the Moon.'),
                          (721,'Inner lane','2054 departure to the 2056 wired-pair insertion.'),
                          (768,'Mercury','Four 10 t workcells reach checkout in 2057, 2061, 2069 and 2075.')]:
        d.polygon([(351,y),(340,y-5),(340,y+5)],fill=TEAL)
        txt(d,(373,y-19),dest,26,INK,'bold');txt(d,(602,y-15),detail,21,MUTE)
    for x in range(69,288,20):line(d,[(x,808),(x+11,808)],GOLD,2)
    txt(d,(309,790),'Unfunded options',26,GOLD,'bold')
    txt(d,(531,795),'Lunar exports   /   Mercury port   /   RF engine customer   /   unbounded factory growth',21,MUTE)
    band(d,[('Campaign launches',str(D['campaign_launches'])),('Mercury workshops',f"{D['selected_mercury_program_net_t']:g} t net"),('Initial near-Earth demo',str(D['milestones']['first_near_Earth_collector'][1])),('Qualified export','0 t / year')])
    footer(d,'Phase rows summarize parallel work packages. Dates are conditional, and the committed program has no engine-service date.')
    save(im,'build_sequence')
if __name__=='__main__':trajectory_plate();program_plate()
