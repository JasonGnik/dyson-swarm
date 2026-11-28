"""Resolve visitor traces to actual occurrence paths. Purchased devices end at their package boundary."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parents[1];OUT=BASE/'out'
B=json.loads((OUT/'assembly.json').read_text());A=B['assemblies']
def resolve(path):
    n=B['root']
    for key in path.split('/'):
        n=next(i['definition'] for i in A[n] if i['id']==key)
    assert n in B['parts']
    return dict(id='article/'+path,part=n,subsystem=B['parts'][n]['subsystem'])
def main():
    wing='wing11/';cass=wing+'cassette-1-1/';tracker=wing+'tracker0/';tile='leaf1/tile-1-01/';card=tile+'card-1-1/'
    legs={
        'Sunlight to compute':[cass+'row-00/cell-00/glass',cass+'row-00/cell-00/die',cass+'via-1-0',cass+'bar-1',cass+'plug-1',
           *[wing+f'tap0-{k}--1' for k in range(5)],wing+'bus0--1',tracker+'lug-1',tracker+'input-tail-1',tracker+'pcb',tracker+'fet0',tracker+'coil0',
           tracker+'output-tail-1',tracker+'out-1',wing+'drop0--1',wing+'hv-1','Wing flex loom 1 1 -1','backplane1-1','breaker1-10',
           'breaker1-1-link','breaker1-11','Protected feeder 1 -1','endpoint1/pole-1-1','endpoint1/stage-tail-1-1','endpoint1/fet0',
           'endpoint1/pcb','endpoint1/primary-1','endpoint1/core-1','endpoint1/secondary-1','endpoint1/return-1','endpoint1/fet2',
           'endpoint1/stage-tail-11','endpoint1/pole-11','hostfeed10-1','leaf1/bus0-1','leaf1/feed0-0--1',tile+'edge-1',tile+'rail0--1',
           tile+'contact0-0--1',card+'blade-1',card+'board',card+'package0'],
        'Package heat to space':[card+'package0',card+'tim0',card+'land0',tile+'plate',tile+'finish-back'],
        'Root loads to bus':[wing+'spar1-0',wing+'bat0',wing+'ferrule1',wing+'head',wing+'hinge/flange',wing+'hinge/shaft',
            wing+'hinge/outer-bush',wing+'hinge/housing',wing+'hinge/rib1',wing+'hinge/tongue',wing+'hinge/pin',wing+'hinge/upper-liner',wing+'hinge/upper',wing+'hinge/shoe','yoke111','bus/deck2'],
        'Vane load to wing':['vane110/foil','vane110/bat0','vane110/hub','vane110/shaft','vane110/ear1','vane110/fork','vane110/az','vane110/bearing','vane110/base','vane110/standoff','arm110/tube1','arm110/lock','arm110/tube0','tip110','tip-pin110',wing+'spar1-4'],
        'Propellant to discharge':['pod1/billet','pod1/scraper','pod1/face','pod1/break','pod1/gate','pod1/duct','pod1/neck','pod1/plenum','pod1/ports','pod1/liner'],
        'Processor heat to petal':['pod1/processor','pod1/sink','pod1/ppu-strap0','pod1/saddle0-10','pod1/saddle-bond0-10','pod1/pipe0-1','pod1/saddle-bond0-12','pod1/saddle0-12','pod1/petal0','pod1/spreader0']}
    routes={k:[resolve(node) for node in nodes] for k,nodes in legs.items()}
    guide={
        'Photovoltaic blanket':('Diced cell, bonded cover slip, printed copper and polyimide laminate','Sunlight','String DC','Carrier and edge batten','Open string or darkened glass','Measure a hot illuminated string, then repeat after irradiation.'),
        'Primary structure':('Mandrel-wound tubes, cut metal fittings and bonded truss nodes','Wing tension and handling load','Hub reaction','Pinned end fittings','Bond slip or local buckling','Proof-load a complete 5 m bay and measure its first flexible mode.'),
        'Deployment mechanisms':('Honed bush, ground shaft and machined gear and clevis','Drive torque and wing moment','Indexed wing rotation','Clevis shoe and yoke','Seizure or excessive backlash','Cycle the loaded journal and release brake in vacuum.'),
        'Compute and heat rejection':('Patterned PCB, ground package lands and roll-formed cold plate','Conditioned DC and data','Compute results and radiated heat','Four captured tile fasteners','Contact delamination or a hot card','Measure package-to-skin resistance and demonstrate card withdrawal.'),
        'Attitude and navigation':('Ground shaft, balanced rim, composite batten or optical barrel','Motor current, sunlight or starlight','Pointing torque or measured attitude','Bolted mount, bearing or locked tip tube','Rotor imbalance, missed lock or lost star fix','Sweep the vane and spin the skew wheel on its installed mount.'),
        'Flight avionics':('Bonded diode package or restrained electrode stack','Sunlight or electrical charge','Attitude signal or safe-mode energy','Deck seat and retention belt','Sensor offset or capacity fade','Exercise safe mode with a failed pack.'),
        'Optical communications':('Ground optical glass, baffled composite barrel and machined shutter','Encoded data and pointing reference','Optical crosslink','Flange and deck standard','Obscured pupil or steering error','Measure the link budget through the installed aperture.'),
        'Host power distribution':('Machined chamber, PCB assemblies and insulated terminations','Protected 1 kV DC','Isolated 96 V and local heat','Converter cold wall and tile harness','Open fuse, winding fault or overheated contact','Measure hot loaded branch voltage and interruption.'),
        'Power conversion and harness':('Wound magnetics, formed cable and insulated converter housing','Cassette DC','Regulated generator bus power','Cold-wall fasteners and cushioned clamps','Open lead or converter fault','Exercise loaded cable loops through cant travel.'),
        'Magnesium propulsion':('Machined cartridge, brazed gas plenum and welded heat pipes','Solid Mg and electrical power','Directed ion flow and rejected heat','Gimballed cartridge band and fork','Oxide, dryout or hot-wall leakage','Measure Mg mass flow, power, deposition and petal temperatures together.'),
        'Bus thermal control':('Bonded graphite, restrained MLI or sealed heat pipes','Equipment heat and external radiation','Thermal radiation','Deck collector and side skins','Loose thermal interface or punctured pipe','Measure deck-to-skin conductance during thermal vacuum cycling.')}
    out=dict(step_sha256=B['step_sha256'],paths=routes,interpretation='Routes identify physical items. Energy conversion, magnetic induction, through-board traces and propellant flow are functional links. The solid-mate ledger records mechanical and conductive proximities separately.',
             guide_columns=['construction','input','output','retention','failure','physical test'],subsystems=guide,
             origin='ASSUMPTION: Earth-built first article. The PLAN lunar wing substitution requires local laminate qualification and imported electronics.')
    assert {v['subsystem'] for v in B['parts'].values()}<=set(guide)
    (OUT/'inspection_paths.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
