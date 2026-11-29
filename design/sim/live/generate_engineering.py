"""Compile the exhibit's part index and linked research library for plain HTTP hosting.

Build dependency: mistune==3.1.4. The released reader has no runtime dependency.
"""
from collections import deque
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit

import mistune

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'web/sim/data'
ENGINE = 'design/engine/caplan/'
LIVE = 'design/sim/live/'
BUDGET = 'design/swarm/satellite/v2/out/budget'
DOCS = {
    'design': ENGINE+'DESIGN.md', 'assumptions': ENGINE+'ASSUMPTIONS.md',
    'physics': 'design/research/BREAKTHROUGHS.md', 'papers': 'design/research/BREAKTHROUGHS_SOURCES.md',
    'collector': 'design/swarm/collector/notes/design.md', 'budget': BUDGET+'.md',
    'guide': LIVE+'README.md', 'tests': LIVE+'TESTS.md',
}
def slug(s):
    return re.sub(r'[^\w-]', '', s.lower().replace(' ', '-'))
def record_id(path):
    return sha256(str(path.relative_to(ROOT)).encode()).hexdigest()[:16]
def read_json(path):
    return json.loads((ROOT/path).read_text())
def write(name, data):
    (DATA/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')

class Renderer(mistune.HTMLRenderer):
    def __init__(self, path, pending):
        super().__init__(escape=True)
        self.path, self.pending = path, pending

    def heading(self, text, level, **attrs):
        name=slug(re.sub('<[^>]+>', '', text))
        return f'<h{level} id="{name}">{text}</h{level}>\n'

    def link(self, text, url, title=None):
        target = urlsplit(unquote(url))
        if target.scheme in ('https','http'):
            if '.md' in target.path.lower():
                return text
            return f'<a href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{text}</a>'
        if target.scheme or target.netloc:
            return text
        path=(self.path.parent/target.path).resolve() if target.path else self.path
        if not path.is_relative_to(ROOT) or any(p.startswith('.') for p in path.relative_to(ROOT).parts):
            return text
        if path.suffix.lower()=='.md' and path.is_file():
            self.pending.append(path)
            fragment=quote(target.fragment,safe='-')
            return f'<a href="#record-{record_id(path)}" data-record="{record_id(path)}" data-heading="{fragment}">{text}</a>'
        if path.is_file():
            rel=quote(path.relative_to(ROOT).as_posix())
            if path.suffix in ('.json','.yaml','.txt','.py','.csv','.mjs','.cjs','.js'):
                return f'<a href="#evidence" data-file="{rel}">{text}</a>'
            return f'<a href="../../{rel}" target="_blank" rel="noopener">{text}</a>'
        return text

    def image(self,text,url,title=None):
        # Plates are reader-initiated. Opening a report never downloads large renders.
        return self.link(text or 'View illustration',url,title)

def generate():
    initial=[ROOT/path for path in DOCS.values()]
    pending=deque(initial)
    documents={}
    while pending:
        path=pending.popleft()
        key=record_id(path)
        if key in documents: continue
        source=path.read_text()
        md=mistune.create_markdown(renderer=Renderer(path,pending),plugins=['table','url','strikethrough'])
        documents[key]={'title':next((x[2:] for x in source.splitlines() if x.startswith('# ')),path.stem),
                        'path':path.relative_to(ROOT).as_posix(),'html':md(source)}
    index={k:record_id(ROOT/v) for k,v in DOCS.items()}
    # Primary readings arrive with the index. Following a secondary citation loads its volume.
    volumes={}
    for key,doc in documents.items():
        if key not in index.values(): volumes.setdefault(key[0],{})[key]=doc
    for volume,docs in volumes.items(): write('reading-'+volume+'.json',docs)
    p=read_json('web/sim/data/parameters.json')
    active=read_json(ENGINE+'exports/caplan_design.json')['active']
    sections=[]
    def part(key,title,summary,formula,meaning,readings,ledgers):
        sections.append(dict(key=key,title=title,summary=summary,equation=formula,meaning=meaning,
                             readings=[(index[k],label,heading) for k,label,heading in readings],
                             ledgers=ledgers))
    part('sun','Sun & motion','The Sun recoils when material leaves one pole. Turn the thrust around for the second half of the trip and the system can finish at rest.',
         '<mi>F</mi><mo>=</mo><mover><mi>m</mi><mo>˙</mo></mover><mi>u</mi><mi>cos</mi><mo>(</mo><mi>θ</mi><mo>)</mo>',
         'Multiply escaping mass per second by its final speed along the flight axis. The mission also accounts for the reaction from pushing the rocky planets.',
         [('design','Run D result and choice of engine','run-d-numbers'),('physics','Derivation of the travel time','1-the-price-of-a-trip'),('assumptions','What the model assumes','')],
         {'Mission at full thrust':active['mission'],'Compared engines':active['comparisons']})
    part('collector','Sunlight collectors','The reference collector has four working wings. Its budget includes the computer and cooling equipment that use the electricity. A power-beaming fleet needs its own mass and efficiency budget.',
         '<mi>P</mi><mo>=</mo><mfrac><mi>L</mi><mrow><mn>4</mn><mi>π</mi><msup><mi>r</mi><mn>2</mn></msup></mrow></mfrac><mi>A</mi><mi>cos</mi><mi>θ</mi>',
         'Sunlight thins with distance squared. A tilted panel offers less area to the incoming light.',
         [('budget','Collector mass, electricity, heat and propellant',''),('collector','Why these wings, actuators and materials',''),('assumptions','Collector and factory assumptions','dyson-swarms-mercury-industry-and-collector-v2')],
         {'Operating budget':read_json(BUDGET+'.json'),'Engine collection budget':active['swarm']})
    part('relay','Polar relays','The polar beams have to pay for every conversion between sunlight and gas heating. Reserve equipment can replace a failed sector.',
         '<msub><mi>P</mi><mi>patch</mi></msub><mo>=</mo><msub><mi>P</mi><mi>collected,pole</mi></msub><msub><mi>η</mi><mi>electric</mi></msub><msub><mi>η</mi><mi>laser</mi></msub><msub><mi>η</mi><mi>delivery</mi></msub>',
         'Multiply the polar share of collected sunlight by the fraction left after each conversion. The remaining light arrives at the pole.',
         [('guide','Where the collected sunlight goes','where-the-collected-sunlight-goes'),('design','Optical and thermal limits','run-d-numbers'),('assumptions','Conversion assumptions and measured comparisons','')],
         {'Conversion chain':active['escape']['chain'],'Routing and aperture':active['swarm'],'Thermal ledger':active['thermal']})
    part('pole','Heated pole & plume','Gas must climb out of the Sun’s gravity before its leftover speed can count toward the escaping jet.',
         '<mi>P</mi><mo>≥</mo><mover><mi>m</mi><mo>˙</mo></mover><mo>(</mo><mfrac><mrow><mi>G</mi><mi>M</mi></mrow><mi>R</mi></mfrac><mo>+</mo><mfrac><msup><mi>u</mi><mn>2</mn></msup><mn>2</mn></mfrac><mo>)</mo>',
         'For initially cold gas, binding energy and terminal kinetic energy set a lower bound. The engineering budget adds ionization and conversion losses.',
         [('physics','Escape work and optimal exhaust speed','light-unbound-propellant-and-cold-solar-gas'),('design','How the speed was chosen','run-d-numbers'),('assumptions','Plasma and exposure assumptions','criswell-directed-outflow-and-planetary-exposure')],
         {'Solar escape budget':active['escape']})
    part('receiver','Planet helpers','Light pushes masses orbiting each planet. Their pull passes the force to the planet. Giant planets also need their own gas drivers.',
         '<msub><mi>a</mi><mi>ring</mi></msub><mo>=</mo><mfrac><mrow><mi>G</mi><mi>m</mi><mi>z</mi></mrow><msup><mi>d</mi><mn>3</mn></msup></mfrac>',
         'For a ring of mass m shifted a distance z above the planet’s center, d is the distance from the center to the ring material. The sideways pulls cancel.',
         [('design','Force transfer, ring construction and actuator choices','planet-and-moon-control'),('assumptions','Force transfer and thermal assumptions',''),('papers','Original papers and measurements','')],
         {'Planet hardware and loads':active['planets'],'Major moons':active['major_moons']})
    part('planets','Planetary orbits','The Sun and planets still attract one another while the engine is on. A second system supplies a reference orbit for the feedback controller.',
         '<msub><mi>a</mi><mi>gravity</mi></msub><mo>=</mo><mfrac><mrow><mi>G</mi><mi>M</mi></mrow><msup><mi>r</mi><mn>2</mn></msup></mfrac>',
         'The pull from each body points toward that body. The integrator adds those pulls and the forces commanded by the helpers.',
         [('design','Planet and Moon control, orbit trials and bounds','planet-and-moon-control'),('physics','What stays with the Sun?','2-what-stays-with-the-sun'),('guide','The live integration','what-moves')],
         {'Initial elements and masses':p['values']['planets'],'Earth irradiance budget':active['climate']})
    part('shepherd','Comet shepherds','A small sustained thrust on a distant nucleus can change where it passes the Sun. Survey completeness limits what this model can establish.',
         '<mi>F</mi><mo>=</mo><mi>m</mi><mi>a</mi>',
         'For the same required acceleration, a heavier comet needs more thrust. The budget scales the number of local heads with nucleus mass.',
         [('design','Thrust heads, ice, power and survey limits','comet-defense'),('assumptions','Comet population and outage assumptions',''),('physics','Gravity, loss and comet risk','2-what-stays-with-the-sun')],
         {'Comet defense and survey':active['comet_defense']})
    values=p['values']
    event=values['active']['events'][1]
    figures={
        'sun':[('Distance along the solar axis',f"{values['target_ly']:.2f} light-years"),('Time with braking',f"{values['active']['mission']['clock_Myr']:.3f} million years")],
        'collector':[('Reference collecting aperture',f"{values['reference_collector_m2']:.1f} m²"),('Reference wet mass',f"{values['collector_kg']:,.0f} kg")],
        'relay':[('Laser wavelength',f"{values['active']['visuals']['beam_wavelength_m']*1e6:g} μm"),('Polar share of collected light',f"{100*values['power_polar_W']/values['power_total_W']:.2f}%")],
        'pole':[('Speed after escape',f"{event['primary_infinity_m_s']/1000:,.0f} km/s"),('Gas leaving per second',f"{event['primary_export_kg_s']/1e12:.1f} trillion kg")],
        'receiver':[('Innermost Earth ring',f"{values['active']['visuals']['ring_radii_m']['EMB'][0]/1000:,.0f} km"),('Planet share of collected light',f"{100*values['power_planets_W']/values['power_total_W']:.2f}%")],
        'planets':[('Integrated planetary systems',str(len(values['planets']))),('Earth reference semimajor axis',f"{values['planets'][2]['elements'][0]:.5f} AU")],
        'shepherd':[('Push on a reference comet',f"{values['shepherd_unit_force_N']:.2f} N"),('Survey observatories',f"{values['active']['comet_defense']['guard_observatories']:,}")],
    }
    for item in sections: item['figures']=figures[item['key']]
    write('engineering.json',dict(sections=sections,index=index,documents={key:documents[key] for key in index.values()},
          register=read_json(ENGINE+'analysis/active_assumptions.json'),gate=read_json(ENGINE+'exports/gate_D.json'),
          provenance=p['provenance']))
    print(f'Engineering reader: {len(sections)} part chapters, {len(documents)} rendered records.')

if __name__=='__main__':
    generate()
