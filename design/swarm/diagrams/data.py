"""Read the producer releases and build auditable, unit-checked figure inputs."""
from __future__ import annotations
import ast
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DESIGN = ROOT.parent
RENDERS = ROOT / 'renders'
sys.path.insert(0, str(ROOT / 'calcs'))
from swarm_common import C, Q_

def read(path):
    return json.loads(path.read_bytes())

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def check(a, b, unit):
    delta = (Q_(a, unit) - Q_(b, unit)).to_base_units()
    if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6):
        raise ValueError(f'Balance error {delta}')

class Release:
    def __init__(self):
        self.inputs = {}
        self.hashes = {}
        for worker in 'collector beaming moon mercury logistics architecture bom'.split():
            for path in sorted((ROOT/worker/'out').glob('*.json')):
                key = str(path.relative_to(ROOT))
                blob = path.read_bytes()
                self.inputs[key] = json.loads(blob)
                self.hashes[key] = digest(blob)
        from snapshot import USED
        self.figure_hashes={k:self.hashes[k] for owner,files in USED.items() for f in files
                            if (k:=f'{owner}/out/{f}.json') in self.hashes}
        def get(key,rev):
            d=self.inputs[key+'.json']
            assert d['revision']==rev,(key,d.get('revision'),rev)
            return d
        self.g=get('collector/out/industrial_generator','r3')
        self.local=get('collector/out/industrial_localization','r3')['reference']
        self.ctrl=get('collector/out/industrial_control','r3')
        self.pilot=get('collector/out/element','r2')
        self.beam=get('beaming/out/beaming','r2')
        self.log=get('logistics/out/logistics','r2')
        self.moon=get('moon/out/moon','r3')
        self.merc=get('mercury/out/mercury','r3')
        self.arch=get('architecture/out/architecture','r3')
        self.cal=get('architecture/out/capture_calendar','r3')
        self.dense=get('architecture/out/dense_reference_current_cap','r3')
        self.engine=get('architecture/out/engine_interface','r3')
        self.peak=self.cal['peak']
        self.q=self.arch['qualified_today']
        self.moon_phases=self.moon['industrial_reference']['phases']
        self.epoch=self.merc['reference']['reference_parameters']['plant_start_year']
        self.v2=max(self.engine['v2_withdrawn_planning_option']['options'],key=lambda x:x['eta_electrical_to_basal'])
        self.test=self.engine['v3_optional_research_link']
        assert self.q['live_elements']==0 and self.cal['reference_end_state_dates']['contemporary_cap']['bounded']['year'] is None
        check(self.local['mass_kg'],sum(p['mass_kg'] for p in self.local['parts']),'kg')
        check(self.local['mass_kg'],sum(p['earth_kg']+p['mercury_kg'] for p in self.local['parts']),'kg')
        check(self.local['mass_kg'],self.merc['reference']['article']['industrial_generator_wet_kg'],'kg')
        assert self.g['materials_by_mass_kg'].get('Xe',0)==0
        self.cap = read(DESIGN/'sim/out/statite_cap_v3.json')
        self.bands = [r['band_AU'] for r in self.arch['geometric_lanes']]
        self.incl = next(iter(self.log['inner_lane'].values()))['transfer']['lane_inclination_ecliptic_deg']
        self.lum = C.L_sun.to('W').magnitude
        self.solar_radius = (C.R_sun / C.AU).to('').magnitude
        # Read the project's JPL Table 1 without importing the planet simulation.
        source = (DESIGN/'sim/nbody.py').read_text()
        self.planets = next(ast.literal_eval(n.value) for n in ast.parse(source).body
                            if isinstance(n, ast.Assign) and any(getattr(t,'id','')=='ELEMENTS' for t in n.targets))
        params = yaml.safe_load((DESIGN/'params.yaml').read_text())
        self.engine_radius = params['engine']['radius_AU']
        moon_ref = read(HERE/'moon_reference.json')
        self.body_radii = {'Earth':(Q_(params['sunshade']['earth_mean_radius_m'],'m')/C.AU).to('').magnitude,
                           'Mercury':(Q_(params['constants']['R_mercury_m'],'m')/C.AU).to('').magnitude,
                           'Moon':(Q_(moon_ref['radius_km'],'km')/C.AU).to('').magnitude}
        self.moon_distance = (Q_(moon_ref['mean_separation_km'],'km')/C.AU).to('').magnitude
        self.station_size = (Q_(read(DESIGN/'cad/v3/exports/station_v3_bom.json')['nominal_axial_span_km'],'km')/C.AU).to('').magnitude
        transcript = (DESIGN.parent/'research/elon_interview.md').read_text()
        sentence = next(s for s in transcript.splitlines() if 'about a terawatt per year' in s and 'a petawatt per year' in s)
        self.rates = [Q_(1, unit+' / year') for unit in re.findall(r'a (terawatt|petawatt) per year',sentence)]
        assert len(self.rates)==2
        self.op = self.g['operating_point']
        g, op = self.g, self.op
        self.parts = {p['name']:p for p in g['parts']}
        check(sum(p['mass_kg'] for p in g['parts']),g['mass_kg'],'kg')
        check(sum(g['materials_by_mass_kg'].values()),g['mass_kg'],'kg')
        check(sum(g['mass_by_subsystem_kg'].values()),g['mass_kg'],'kg')
        check(sum(p['mass_kg']*p['import_fraction'] for p in g['parts']),g['first_fill_precision_import_kg'],'kg')
        self.reflected = op['PV_direct_reflected_W']
        self.heat = op['PV_emitted_W'] + op['PV_to_rack_net_IR_W']
        self.electric = g['P_electric_dispatched_W']
        self.meter = g['P_named_load_W']
        self.gen_loss = self.electric - g['P_bus_dispatched_W']
        self.host_loss = g['P_bus_dispatched_W'] - self.meter
        check(self.reflected+self.heat+self.electric,g['P_sun_intercepted_W'],'W')
        check(self.gen_loss, sum(op[k] for k in ('tap_loss_W','MPPT_loss_W','gen_trunk_loss_W')),'W')
        # Host balance includes the controls drawn from the receiving bus.
        check(op['rack_emitted_W'],op['rack_net_electrical_heat_W']+op['rack_external_absorbed_W'],'W')
        check(self.meter+self.gen_loss+self.host_loss,self.electric,'W')
        assert all(v == 0 for v in [g['P_beamed_W'], self.beam['firm_external_W'], self.beam['firm_engine_W']])
        self.history = self.arch['service_histories']
        self.targets = self.log['milestones']['targets']
        candidate=self.inputs.get('bom/out/bom.json',{})
        self.bom=candidate if candidate.get('revision')=='r3' else None
        if self.bom:self.figure_hashes['bom/out/bom.json']=self.hashes['bom/out/bom.json']
        self.sources = {key: digest(path.read_bytes()) for key,path in {
          'design/sim/out/statite_cap_v3.json':DESIGN/'sim/out/statite_cap_v3.json',
          'design/sim/nbody.py':DESIGN/'sim/nbody.py','design/params.yaml':DESIGN/'params.yaml',
          'research/elon_interview.md':DESIGN.parent/'research/elon_interview.md',
          'design/cad/v3/exports/station_v3_bom.json':DESIGN/'cad/v3/exports/station_v3_bom.json',
          'diagrams/moon_reference.json':HERE/'moon_reference.json',
          'swarm/calcs/swarm_common.py':ROOT/'calcs/swarm_common.py'}.items()}

def orbit_points(elements, samples=360):
    """Focus-centred ellipse, rotated from its orbital plane into J2000 ecliptic coordinates."""
    a,e,inc,_,peri,node = elements
    i,w,n = np.radians([inc,peri-node,node])
    E = np.linspace(0,2*np.pi,samples+1)
    x,y = a*(np.cos(E)-e),a*np.sqrt(1-e**2)*np.sin(E)
    xp,yp = x*np.cos(w)-y*np.sin(w),x*np.sin(w)+y*np.cos(w)
    return np.stack([xp*np.cos(n)-yp*np.cos(i)*np.sin(n),xp*np.sin(n)+yp*np.cos(i)*np.cos(n),yp*np.sin(i)],axis=-1)
