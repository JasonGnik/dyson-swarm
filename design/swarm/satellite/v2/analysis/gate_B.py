"""Combine the collector's engineering, art and browser evidence into its Phase 2 gate."""
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[1]
OUT,RENDERS,WEB=BASE/'out',BASE/'renders',BASE.parents[3]/'web/collector'
MIB=1024**2
REQUIRED=['overview','exploded_hinge','compute_cutaway','heat_path']


def load(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def image_record(path, hardware=True):
    if not path.is_file(): return {'ok':False,'missing':True}
    try:
        with Image.open(path) as im:
            im.load()
            # Exclude the title, key and caption so type cannot pass a blank plate.
            crop=im.crop((52,158,1430,887)) if hardware else im
            a=np.asarray(crop.convert('L'))
            return dict(ok=im.format=='PNG' and (not hardware or (im.width>=1920 and im.height>=1080))
                        and float(np.mean(a>48))>.025 and float(np.std(a))>8,
                        size=list(im.size),bytes=path.stat().st_size,sha256=sha(path),
                        lit_fraction=float(np.mean(a>48)),luma_std=float(np.std(a)))
    except (OSError,ValueError) as exc:
        return {'ok':False,'error':str(exc)}


def main():
    gate=load(OUT/'gate_A.json'); budget=load(OUT/'budget.json')
    smoke=load(OUT/'viewer_smoke.json'); review=load(BASE/'render/plate_review.json')
    rows=[]
    def row(label,status,detail):
        if isinstance(status,bool):status='PASS' if status else 'FAIL'
        rows.append({'check':label,'status':status,'evidence':detail})
    def same(path,expected):
        return bool(expected) and sha(path)==expected
    light=gate.get('web',{}).get('light',{}); full=gate.get('web',{}).get('full',{})
    row('Run A engineering',gate.get('collector_checks_pass') is True,
        f"{gate.get('passed_checks',0)} collector checks passed, {gate.get('failed_checks','?')} failed. See gate_A.json.")
    step=sha(OUT/'collector_v2.step')
    row('Revision and viewer model',bool(step) and step==budget.get('step_sha256')==light.get('step_sha256')==full.get('step_sha256')
        and same(OUT/'collector_v2.glb',full.get('sha256'))
        and same(OUT/'collector_v2_light.glb',light.get('sha256'))
        and same(WEB/'collector_v2_light.glb',light.get('sha256')),
        'Run A, budget, full GLB, installed viewer copy and native STEP fingerprint.')
    try: packed=(gzip.decompress((WEB/'collector_v2_light.glb.gz').read_bytes())==(WEB/'collector_v2_light.glb').read_bytes())
    except (OSError,EOFError):packed=False
    row('Static compressed model',packed,'The served gzip payload expands byte-for-byte to the light GLB.')
    records={}
    for key in dict.fromkeys(REQUIRED+list(review.get('plates',{}))):
        record=records[key]=image_record(RENDERS/(key+'.png'))
        row(key+'.png',record['ok'] and record.get('sha256')==review.get('plates',{}).get(key),
            f"{record.get('size','missing')}, {record.get('bytes',0)/MIB:.2f} MiB. Image-area luminance and inspected-file digest checked.")
    row('v4 comparison sheet',same(RENDERS/'comparison.jpg',review.get('comparison_sha256')),
        'Four equal-size view pairs include the station, hub, exploded panel and service plate.')
    checks=smoke.get('checks',{})
    files=smoke.get('viewer_sha256',{})
    evidence_current=bool(files) and all(same((OUT if f in ('exploded_transforms.json','inspection_paths.json') else WEB)/f,h) for f,h in files.items())
    row('Live browser and controls',bool(smoke.get('passed') and evidence_current and checks and all(checks.values())
        and not smoke.get('errors') and smoke.get('model_sha256')==light.get('sha256')),
        f"{sum(checks.values())}/{len(checks)} browser assertions. Chromium {smoke.get('browser','unavailable')}. Picking, mass, filters and pixel-exact reassembly.")
    paths=[p for parent in (WEB,OUT,RENDERS,BASE/'render',BASE/'analysis') for p in parent.rglob('*') if p.is_file()]
    largest=max(paths,key=lambda p:p.stat().st_size)
    row('Individual file size',largest.stat().st_size<50_000_000,f"Largest deliverable is {largest.name} at {largest.stat().st_size/MIB:.2f} MiB.")
    row('Hero download',0<light.get('bytes',0)<=8*MIB and 0<full.get('bytes',0)<=16*MIB,
        f"Light {light.get('bytes',0)/MIB:.2f} MiB / 8 mobile. Full {full.get('bytes',0)/MIB:.2f} MiB / 16 desktop.")
    metrics={}
    for device in ['desktop','mobile']:
        d=smoke.get('devices',{}).get(device,{})
        screen=RENDERS/('viewer.png' if device=='desktop' else 'viewer_mobile.png')
        rec=image_record(screen,False);records[screen.stem]=rec
        row(device+' snapshot',rec['ok'] and same(screen,d.get('screenshot_sha256')),f"{rec.get('size','missing')}. Actual browser capture.")
        tours=d.get('tour',{});valid=all(str(i) in tours for i in (0,2,3))
        metric=metrics[device]={}
        if not valid:
            row(device+' performance evidence','OPEN','No complete three-view trace.');continue
        transfer=d['transfer_bytes']/MIB;seconds=d['ready_ms']/1000
        calls=max(v['draw_calls'] for v in tours.values());tris=max(v['triangles'] for v in tours.values())
        geometry=max(v['geometry_bytes'] for v in tours.values())
        # Budget proxy for the active scene. Allow 32 MiB for PMREM, source maps and selection,
        # plus 8 bytes/pixel for colour+depth times MSAA and two resolved/display buffers.
        memory=32+(geometry+8*np.prod(d['backbuffer'])*(d['samples']+2))/MIB
        desk=device=='desktop'; cap=16.7 if desk else 33.3
        times=[round(tours[str(i)]['p95_ms'],1) for i in (0,3,2)]
        metric.update(first_MiB=transfer,ready_s=seconds,peak_calls=calls,peak_triangles=tris,estimated_MiB=memory,p95_ms=times)
        row(device+' first transfer',transfer<=3,f'{transfer:.2f} MiB / 3 MiB over the local static server, including modules and model.')
        row(device+' interactive time',seconds<=3,f'{seconds:.2f} s / 3.00 s from navigation, empty cache, 10 Mbit/s, 100 ms RTT.')
        row(device+' rendering budget',bool(calls<=(220 if desk else 120) and tris<=(1e6 if desk else 250000) and memory<=(350 if desk else 150)),
            f'{calls} draw calls, {tris:,} triangles, approximately {memory:.1f} MiB of resident resources at the busiest sampled view.')
        row(device+' software frame timing',max(times)<=cap,
            f'Overview / hinge / tile p95 of {times[0]:.1f} / {times[1]:.1f} / {times[2]:.1f} ms. Target {cap:.1f} ms.')
    row('Physical integrated GPU and phone','OPEN','The two viewport captures use Chromium with SwiftShader. Named laptop and phone runs are outstanding.')
    rubric=review.get('rubric',[])
    score=sum(r[1] for r in rubric)
    row('Anti-Lego visual rubric',len(rubric)==5 and score>=9 and rubric[0][1]==2 and rubric[2][1]==2,
        f'{score}/10. Release requires 9/10 and full marks on function and geometry integrity.')
    row('Jason’s appearance verdict','OPEN','Jason has the four-view comparison and review prompts below.')
    suites=gate.get('repository_reference_suites',{})
    row('Run A shared reference suites',suites.get('engine',{}).get('counts',{}).get('FAIL')==0
        and suites.get('swarm',{}).get('counts',{}).get('FAIL')==0,
        f"Carried forward. Engine {suites.get('engine',{}).get('counts',{}).get('FAIL','?')} failures. Swarm {suites.get('swarm',{}).get('counts',{}).get('FAIL','?')} failures. See reference_evals.json.")
    row('Sparse-swarm entry and wired-path tour','OPEN','This inspector starts at one spacecraft. Six run A BOM routes are available in inspection_paths.json. The Phase 2 sparse-swarm entry and guided wire walk remain open.')
    headline={}
    if budget:
        m=budget['mass'];n=budget['nominal'];f=budget['full_burn'];p=budget['propellant']
        headline=dict(wet_kg=m['wet_kg'],dry_kg=m['dry_kg'],rail_kW=n['power']['rail_W']/1000,
            dispatched_bus_kW=n['power']['bus_W']/1000,spare_kW=n['electrical_margin_W']/1000,
            thermal_margin_K=min(min(c['temperature_margins_K'].values()) for c in (n,f)),
            installed_Mg_kg=m['propellant_kg'],usable_Mg_kg=p['usable_Mg_kg'],available_m_s=p['available_m_s'],
            clear_lane_required_m_s=p['required_m_s'],reserve_m_s=p['margin_m_s'],aged_slot_required_m_s=p['aged_reference_held_slot_m_s'])
    release='PASS' if all(r['status']=='PASS' for r in rows) else 'HOLD'
    report=dict(phase=2,release=release,checks=rows,rubric=rubric,score=score,budget=headline,
        run_A=dict(sha256=sha(OUT/'gate_A.json'),passed=gate.get('passed_checks'),failed=gate.get('failed_checks')),
        viewer_smoke_sha256=sha(OUT/'viewer_smoke.json'),images=records,performance=metrics,jason_review=review.get('jason_review',[]))
    (OUT/'gate_phase2.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    md=['# Phase 2 collector gate','',f'**Release decision — {release}.** The provisional visual score is {score}/10. Jason’s appearance review and measurements on physical devices remain open.','',
        '## Spacecraft budget','']
    if headline:
        md+=['The proposed spacecraft weighs {wet_kg:,.1f} kg fueled and {dry_kg:,.1f} kg dry. The computer receives {rail_kW:.0f} kW. In clear sunlight the bus dispatches {dispatched_bus_kW:.1f} kW and the derated system has {spare_kW:.1f} kW of spare rail capacity.'.format(**headline),'',
        'The smallest modeled temperature margin is {thermal_margin_K:.2f} K at a solar-cell contact. The cartridges carry {installed_Mg_kg:.0f} kg of magnesium, of which {usable_Mg_kg:.0f} kg is usable. The clear lane requires {clear_lane_required_m_s:.2f} m/s from {available_m_s:.2f} m/s available, leaving {reserve_m_s:.2f} m/s. Holding the aged slot requires {aged_slot_required_m_s:.2f} m/s and exceeds that allowance. [Operating cases](budget.md)'.format(**headline),'']
    md+=['## Acceptance','', '| Check | Result | Evidence |','|---|---|---|']
    md += [f"| {r['check']} | **{r['status']}** | {r['evidence']} |" for r in rows]
    md+=['','## Visual critique','','[Compare the plates against v4](../renders/comparison.jpg).','','| PLAN criterion | Score | Observation |','|---|---:|---|']
    md += [f'| {label} | {points}/2 | {note} |' for label,points,note in rubric]
    md+=['','## Browser measurements','','The fixed tour drags the camera for ten seconds each around the spacecraft, wing joint and compute tile. Both viewport tests ran on the same software renderer. The estimated memory adds the measured mesh buffers, the multisampled colour and depth buffers and a 32 MiB allowance for lighting maps, textures and selection. Driver allocations can differ. [Raw browser evidence](viewer_smoke.json)','',
         '## For Jason','']+['- '+q for q in report['jason_review']]
    (OUT/'GATE_PHASE2.md').write_text('\n'.join(md)+'\n')
    print(release, f'{score}/10', ', '.join(r['check'] for r in rows if r['status']=='FAIL'))
    return release

if __name__=='__main__':
    raise SystemExit(0 if main()=='PASS' else 1)
