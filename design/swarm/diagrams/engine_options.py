"""Use the engine team's momentum accounting and preserve the basis of historical screens."""
import importlib.util
import json
import math
from data import DESIGN, digest
from style import WidePlate, TEAL, AMBER, BLUE, PINK, GRID, INK, DIM, MUT, power

def scientific(value,spec='.3g'):
    # MathText provides signed exponents across the full font set.
    pretty=format(value,spec)
    if 'e' not in pretty:return pretty
    mantissa,exponent=pretty.split('e')
    return f'{mantissa} × 10$^{{{int(exponent)}}}$'

def engine_options(d):
    script=DESIGN/'engine/diagrams/make_diagrams.py'
    spec=importlib.util.spec_from_file_location('engine_chart_source',script)
    engine=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    d.sources['design/engine/diagrams/make_diagrams.py']=digest(script.read_bytes())
    class EngineData(engine.Data):
        def read(self,path):
            raw=(self.root/path).read_bytes()
            d.sources['design/'+path]=digest(raw)
            return json.loads(raw)
    model=EngineData(DESIGN)
    rows=engine.push_rows(model)
    assert all(math.isfinite(row.value) and row.value>0 for row in rows)
    v2=d.v2; test=d.test
    options=d.engine['v2_withdrawn_planning_option']['options']
    engineered=min(options,key=lambda r:r['eta_electrical_to_basal'])
    def extended(option):
        return next(r for r in option['cases'] if r['case'].startswith('extended receivers'))
    favorable,hardware=extended(v2),extended(engineered)
    p=WidePlate(2000,1460,'Engine alternatives','How much push does a watt of sunlight buy?',
        'The bars show modeled force per watt intercepted at the source. For powered engines, that includes the losses in their assumed delivery routes.')
    p.text(55,268,'ENGINE & WIND MODEL',17,TEAL,mono=True)
    p.text(480,268,'PUSH MAGNITUDE  ·  NEWTONS PER SUNLIGHT WATT  ·  LOG SCALE',17,TEAL,mono=True)
    labels=['Photon cap','Laser spots','Radio heating','Alfvén waves · trial launcher','Alfvén waves · ideal launcher','Alfvén waves · engineered actuator','Orbiting tug ring','Hover station','Directly escaping gas']
    notes=['Northward · cap alone','Favorable laser case; central case has no wind','Heating layer fails the transport check','Partial coupling · historical radio relay','Perfect coupling · historical radio relay','Optical supply · actuator coupling unverified','Northward · assumes perfect capture','Southward · ideal lift bound','Southward · ideal lift bound']
    assert len(rows)==len(notes)
    xleft,xright=481,1340
    tick_lo=math.floor(math.log10(min(r.value for r in rows))); tick_hi=math.ceil(math.log10(max(r.value for r in rows)))
    def xpos(v):return xleft+(math.log10(v)-tick_lo)/(tick_hi-tick_lo)*(xright-xleft)
    for e in range(tick_lo,tick_hi+1):
        x=xpos(10**e);p.line([(x,302),(x,734)],GRID,.8)
        if (e-tick_lo)%2==0:p.text(x,762,scientific(10**e),18,MUT,ha='center')
    for i,(r,label,note) in enumerate(zip(rows,labels,notes)):
        y=326+i*48
        col=TEAL if i==0 else AMBER if math.isfinite(r.upper) else BLUE
        p.text(55,y,label,24,col if i==0 else INK,bold=True)
        p.rect(xleft,y-5,xpos(r.value)-xleft,10,col)
        if math.isfinite(r.upper):
            p.line([(xpos(r.value),y),(xpos(r.upper),y)],PINK,7);p.dot(xpos(r.upper),y,5,PINK)
        number=scientific(r.value,'.2g')+(' – '+scientific(r.upper,'.2g') if math.isfinite(r.upper) else '')
        p.text(1382,y-8,number,21,col,bold=True)
        p.text(1382,y+14,note,18,DIM)
    p.line([(54,799),(1946,799)],GRID)
    p.text(55,845,'Earlier lift screens',30,INK,bold=True)
    p.text(1020,845,'What the Alfvén power request would take',30,INK,bold=True)
    historical=model.docs[engine.LIFT_COMPARE]
    cases=historical['cases']
    upper_bounds={}
    for key in ('radio_free_free','laser_free_free','direct_electric_ceiling'):
        r=cases[key]
        upper_bounds[key]=r['mdot_at_reference_kg_s']*r['v_inf_m_s']/historical['reference_sunlight_W']
    p.text(55,889,'Idealized aligned outflow: all escaping gas pushes in one direction.',21,DIM)
    lo=math.floor(math.log10(min(upper_bounds.values())))
    hi=math.ceil(math.log10(max(upper_bounds.values())))
    def position(value):return 300+425*(math.log10(value)-lo)/(hi-lo)
    for exponent in range(lo,hi+1,4):
        x=position(10**exponent);p.line([(x,917),(x,1050)],GRID,.8)
        p.text(x,1074,scientific(10**exponent),16,MUT,ha='center')
    for i,(label,(key,value)) in enumerate(zip(('Radio absorption','Laser absorption','Direct electric ceiling'),upper_bounds.items())):
        y=935+i*43
        p.text(55,y,label,22)
        p.rect(300,y-4,position(value)-300,8,PINK)
        p.text(755,y,scientific(value,'.2g')+' N/W',20,PINK,bold=True)
    p.text(55,1126,'Passive surface heating, Matloff and Caplan binding-only cases have zero terminal speed.',20,DIM)
    p.text(55,1171,'Unrated: thermal wind, electron and ion cyclotron heating, Criswell pulsing or',20,DIM)
    p.text(55,1204,'ring pinch, and Svoronos lift. Their models lack a sunlight-to-directed-thrust value.',20,DIM)
    p.text(1020,901,f'Withdrawn v2 request   ·   {scientific(v2["basal_W"])} W into waves',25,AMBER,bold=True)
    p.text(1020,943,f'At {favorable["propagation_capture"]:.0%} optical interception and {v2["eta_electrical_to_basal"]:.0%} antenna coupling, the generators',22,DIM)
    p.text(1020,977,f'must capture {favorable["captured_fraction_Lsun"]:.1%} of the Sun. The modeled actuator would require',22,DIM)
    p.text(1020,1011,f'{hardware["captured_fraction_Lsun"]:,.0f} times the Sun’s total light. No feasible operating date.',22,DIM)
    p.text(1020,1073,f'Optional v3 test   ·   {power(test["required_incident_on_W"])} incident while on',25,TEAL,bold=True)
    p.text(1020,1116,f'{power(test["average_incident_W"])} duty-averaged at the article. One remote source host delivers',22,DIM)
    p.text(1020,1150,f'at most {1000*test["single_host_incident_ceiling_W"]:.1f} mW there in the design calculation. No propulsion credit.',22,DIM)
    p.line([(54,1272),(1946,1272)],GRID)
    p.text(55,1315,'QUALIFIED TODAY',17,MUT,mono=True)
    p.text(55,1353,f'No operating stellar engine · {power(test["firm_W"])} firm engine service',24,bold=True)
    p.text(1020,1315,'REFERENCE DESIGN',17,TEAL,mono=True)
    p.text(1020,1353,f'Photon cap alone · {scientific(d.dense["cap_only_baseline_N"])} N northward',24,TEAL,bold=True)
    p.line([(54,1388),(1946,1388)],GRID)
    p.text(55,1425,'Sources  ·  Engine momentum ledger, cap case S and v3 lift_compare.json  /  ARCH engine_interface.json. Log bars start at the plotted decade. Active cases depend on hypothetical power delivery.',18,MUT)
    p.save('diagram_engine_options')
    d.early_aligned_bounds=upper_bounds
    d.engine_rates={row.name:{'N_per_intercepted_W':row.value,'upper':row.upper if math.isfinite(row.upper) else None} for row in rows}
