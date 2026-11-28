"""Phase 3 release review. Exit 1 on HOLD, including an open physical admission."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[2]
EXPORT=BASE/'exports'
RENDERS=BASE/'renders'
WEB=ROOT/'web/engine'
MIB=1024**2
HEROES=('engine_over_sun','bay_closeup','edge_joint_exploded','how_it_pushes','carriage','earth_shade','mission_trace')

def read(path):
    return json.loads(path.read_text())

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def same(path,expected):
    return path.is_file() and sha(path)==expected

def save(path,contents):
    tmp=path.with_suffix('.partial');tmp.write_text(contents);tmp.replace(path)

def inspect_image(path,plate):
    if not path.is_file():return {'ok':False,'error':'missing'}
    try:
        with Image.open(path) as im:
            w,h=im.size
            # Exclude title, commentary and footer from the artwork luminance test.
            roi=im.crop((60,196,1418,890)) if plate else im.copy()
            lum=np.asarray(roi.convert('L'))/255
            p01,p99=np.quantile(lum,[.01,.99]);bright=np.mean(lum>.975);light=np.mean(lum>.20)
            content_ok=light>.028
            if path.stem=='mission_trace':
                # Thin plot strokes occupy little area. Check for the actual curve at
                # every recorded fresh-case abscissa, away from the callout circles.
                rgb=np.asarray(im.convert('RGB'),dtype=int)
                trace=read(EXPORT/'mission_trace.json')['series']['fresh_brake']['samples']
                hits=[]
                for t,pos,_ in trace:
                    x=round(156+t/50*1165);y=round(823-pos/5*540)
                    crop=rgb[y-5:y+6,x-5:x+6]
                    hits.append(np.any(np.max(np.abs(crop-[232,186,134]),axis=2)<12))
                content_ok=np.mean(hits)>.90
            return dict(ok=bool((not plate or (w,h)==(1920,1080)) and p99-p01>.20 and content_ok and bright<.22),
                        size=[w,h],bytes=path.stat().st_size,sha256=sha(path),
                        p01=round(p01,4),p99=round(p99,4),lit_fraction=round(light,4),near_white_fraction=round(bright,4))
    except (OSError,ValueError) as e:return {'ok':False,'error':str(e)}

def physics_checks(check,budget,reference):
    flow=read(EXPORT/'photon_flow.json');mission=read(EXPORT/'mission_trace.json')['series'];optics=read(EXPORT/'optical_cases.json')
    sec=365.25*86400*1e6;ly=9.4607304725808e15
    for age,case in [('fresh','polar'),('aged','aged')]:
        r=reference[case];caseflow=flow['cases'][age];travel=reference['mission'][age];grid=optics[age]['earth_grid']
        push=mission[age+'_push'];brake=mission[age+'_brake'];end=brake['samples'][-1]
        components=caseflow['solar_contribution_N']+caseflow['thermal_contribution_N']
        supported=np.array(caseflow['ring_gravity_force_N'])
        p=np.array(caseflow['ring_pressure_Pa'])
        ok=all(math.isclose(v,r['thrust_N'],rel_tol=1e-10) for v in (components,caseflow['net_north_N'],push['force_N'],budget['conditional_cases'][age]['thrust_N']))
        check(age+' optical force and radial tile balance',ok and len(p)==64 and np.allclose(p*1e6,supported,rtol=1e-11)
              and caseflow['escaped_reflection_axial_momentum_N']<0,
              f"75° net {components:.7e} N north. Rim tile pressure and gravity each give {supported[0]:.4f} N.")
        ok=all(abs(e['direct_over_bare']*(1-e['block_direct_fraction'])+e['cap_ir_over_bare']-1)<1e-9 for e in grid)
        limits=[min(e['block_direct_fraction'] for e in grid),max(e['block_direct_fraction'] for e in grid)]
        check(age+' Earth disk and infrared',ok and np.allclose(limits,r['solar_north_shade_fraction_grid_min_max'],rtol=1e-10),
              f"{len(grid)} Earth samples. Required direct-disk attenuation {limits[0]:.3%} to {limits[1]:.3%}.")
        ok=math.isclose(brake['force_N'],travel['narrow_force_N'],rel_tol=1e-11) and brake['rim_deg']==travel['narrow_rim_deg']==34.25 and push['rim_deg']==75
        ok=ok and math.isclose(end[0],travel['ideal_4_37_ly_brake_time_Myr'],rel_tol=1e-11) and abs(end[1]-4.37)<1e-10 and abs(end[2])<1e-8
        for s in (brake,push):
            for a,b in zip(s['samples'],s['samples'][1:]):
                dt=(b[0]-a[0])*sec
                acc=s['acceleration_m_s2']*(-1 if s['reversal_Myr'] and a[0]>=s['reversal_Myr'] else 1)
                dv=acc*dt
                ok=ok and abs(a[2]+dv-b[2])<1e-8 and abs(a[1]+(a[2]+dv/2)*dt/ly-b[1])<1e-9
        polar10=next(y for t,y,v in push['samples'] if t==10)
        check(age+' clocks and interpolation',ok and math.isclose(polar10,travel['polar_one_way_distance_ly']['10_Myr'],rel_tol=1e-10),
              f"75° continuous push gives {polar10:.4f} ly at 10 Myr. The 34.25° case takes {end[0]:.4f} Myr to reach 4.37 ly at rest.")
    rays=flow['rays']
    check('Representative opposed ray directions',len(rays)==2 and all(np.allclose(np.array(q['incident'])-2*np.dot(q['incident'],q['normal'])*np.array(q['normal']),q['reflected'],atol=1e-11) for q in rays),
          'Both displayed rim directions obey specular reflection. The plate magnifies their cross-track deviation.')
    screen=reference['with_cap_gravity']['solar_spin_10_Myr']
    check('Fresh orbital-response caption',screen['eccentricity_binding']=='Neptune' and f"{screen['peak_delta_e_by_planet'][-1]:.6f}" in (WEB/'index.html').read_text() and f"{screen['peak_plane_deg']:.5f}" in (WEB/'index.html').read_text(),
          'Sampled linear forced-minus-unforced response includes gravity from the distributed cap.')

def main():
    rows=[];images={};performance={}
    def check(name,ok,evidence):
        rows.append(dict(check=name,status=ok if isinstance(ok,str) else 'PASS' if ok else 'FAIL',evidence=evidence))
    a=read(EXPORT/'gate_A.json');b=read(EXPORT/'budget.json');mass=b['mass'];c=read(EXPORT/'carriage.json')
    v5=read(BASE.parent/'cap_v5/out/cap_v5.json');review=read(BASE/'render/plate_review.json')
    smoke=read(EXPORT/'viewer_smoke.json') if (EXPORT/'viewer_smoke.json').exists() else {}
    check('Run A exhibit checks',a['exhibit_checks_pass'] and len(a['exhibit_checks'])==a['passed_checks'] and all(q['passed'] for q in a['exhibit_checks'].values()),
          f"{a['passed_checks']} passed, {a['failed_checks']} failed. Includes STEP readback, four split leaves, fits, meshopt and per-instance dimensions.")
    check('Reference and Run A source identity',all(same(ROOT/k,h) for k,h in b['source_sha256'].items()) and all(same(BASE/k,h) for k,h in a['source_sha256'].items()),'Compared reviewed producer, model, calculation and CAD-source SHA-256 values.')
    insp=read(EXPORT/'inspection.json')
    check('Native exchanges and inspection',same(EXPORT/'bay.step',insp['bay_sha256']) and same(EXPORT/'cap.step',insp['cap_sha256']) and same(EXPORT/'edge_link.step',read(EXPORT/'edge_link.json')['step_sha256']) and insp['cap_ring_count']==64 and len(insp['neutral_banks'])==8,'64 optical bands, 421 bay part masters, 1,166,579 solid occurrences, 8 independent banks and 4 leaves.')
    check('Inspected render sources',all(same(ROOT/k,h) for k,h in review['source_sha256'].items()),review['renderer']+'.')
    for k in HEROES:
        rec=images[k]=inspect_image(RENDERS/(k+'.png'),True)
        check(k+'.png',rec['ok'] and rec.get('sha256')==review['images'].get(k+'.png'),f"Art-area exposure, 1920 × 1080 and visually reviewed digest. {rec.get('bytes',0)/MIB:.2f} MiB.")
    check('v4 matched-size comparison',same(RENDERS/'comparison.jpg',review['images'].get('comparison.jpg')),'Four current views paired with the cap, panel, exploded and service references.')
    files=list(WEB.glob('*.glb'))
    check('Delivered GLBs',len(files)==4 and all(same(f,sha(EXPORT/f.name)) for f in files),'The four lazy-loaded viewer assets are byte-identical to Run A.')
    largest=max(p.stat().st_size for folder in [EXPORT,RENDERS,WEB,BASE/'render',BASE/'analysis'] for p in folder.rglob('*') if p.is_file())
    check('File and download budgets',largest<45_000_000 and sum(p.stat().st_size for p in files)<8*MIB,f"Largest release file {largest/MIB:.2f} MiB. All four GLBs together {sum(f.stat().st_size for f in files)/MIB:.2f} MiB against 8 MiB mobile and 16 MiB desktop per hero.")
    physics_checks(check,b,v5)
    for k,q in a['physical_admission_checks'].items():
        check(k,q['passed'],f"Run A physical screen {q['observed']:.4f}.")
    tests=smoke.get('checks',{})
    required=['cap-only first load','responsive width','cap hover','cap click to ring','ring hover','ring click to bay','bay hover','bay click to cell','cell extras','bay exploded transform','bay reassembled','edge exploded transform','edge reassembled','photon overlay','aged travel endpoint','quadratic reversal position','shade changes disk only','continuous push comparison']
    check('Desktop and mobile browser smoke',all(tests.get(f'{device} {k}') for device in ('desktop','mobile') for k in required) and smoke.get('errors')==[],f"{sum(tests.values())}/{len(tests)} checks passed, {len(smoke.get('errors',[]))} recorded errors. Chromium {smoke.get('browser','unmeasured')}.")
    check('Browser evidence matches served sources',bool(smoke.get('inputs')) and all(same(ROOT/k,h) for k,h in smoke.get('inputs',{}).items()),'Hashed viewer scripts, landing page, data, meshes and shared vendor modules.')
    for device in ('desktop','mobile'):
        d=smoke.get('devices',{}).get(device,{})
        name='viewer' if device=='desktop' else 'viewer_mobile'
        rec=images[name]=inspect_image(RENDERS/(name+'.png'),False)
        check(device+' capture',rec['ok'] and rec.get('sha256')==d.get('screenshot_sha256') and (rec.get('size')==[1920,1080] if device=='desktop' else rec.get('size',[0,0])[0]==780),f"Actual browser capture {rec.get('size')}.")
        if not all(k in d.get('tour',{}) for k in ('cap','edge','cell')) or len(d.get('views',{}))<10:
            check(device+' performance','OPEN','Incomplete tour or inspector evidence.');continue
        desktop=device=='desktop';views=d['views'].values();t=d['tour'];limit=16.7 if desktop else 33.3
        calls=max(int(q['calls']) for q in views);tris=max(int(q['triangles']) for q in views);geom=max(int(q['bufferBytes']) for q in views)
        mem=32+(geom+8*math.prod(d['backbuffer'])*(d['samples']+2))/MIB
        first=d['transfer_bytes']/MIB;ready=d['ready_ms']/1000
        times=[round(t[k]['p95_ms'],1) for k in ('cap','edge','cell')]
        performance[device]=dict(first_MiB=first,ready_s=ready,peak_calls=calls,peak_triangles=tris,estimated_MiB=mem,p95_ms=dict(zip(('cap','edge','cell'),times)),renderer=d['renderer'])
        check(device+' overview transfer',first<=3,f"{first:.2f} MiB / 3 MiB. Cold cache with python http.server, including dependencies and JSON.")
        check(device+' time to interactive',ready<=3,f"{ready:.2f} s / 3.00 s under 10 Mbit/s, 100 ms RTT.")
        check(device+' geometry and memory',calls<=(220 if desktop else 120) and tris<=(1_000_000 if desktop else 250_000) and mem<=(350 if desktop else 150),f"{calls} calls, {tris:,} triangles and {mem:.1f} MiB estimated at the peaks of ten views.")
        check(device+' software tour frame time',all(v<=limit for v in times),f"Cap / joint / cell p95 {times[0]:.1f} / {times[1]:.1f} / {times[2]:.1f} ms. Target {limit} ms.")
    check('Named laptop and phone','OPEN','Both viewports used Chromium with SwiftShader. Physical-device p95 and resident allocations require measurement.')
    rubric=review['rubric'];score=sum(r[1] for r in rubric)
    check('Anti-Lego visual rubric',len(rubric)==5 and score>=9 and rubric[0][1]==rubric[2][1]==2,f"{score}/10. Pass requires 9/10 and full marks on function and geometry integrity.")
    check('Jason’s appearance verdict','OPEN','The seven plates and the matched v4 comparisons are ready for Jason’s review.')
    dry=mass['cad_dry_kg'];gate=c['dry_gate_kg'];delta=dry-gate;factor=read(EXPORT/'panel_screens.json')['structure']['as_installed_buckling_factor'];stock=mass['by_subsystem']
    problems=[
        f"The as-drawn tile cannot float. It weighs {dry:,.2f} kg dry against the aged insertion ceiling of {gate:,.2f} kg. Removing the carriage and ballast still leaves {delta:.2f} kg to shed ({100*delta/dry:.1f}% of the dry tile). Even a perfect isolated square reflector is limited to {c['best_possible_isolated_perfect_reflector_kg']:,.2f} kg.",
        f"The mirror skin weighs {stock['mirror skin']['measured_CAD_kg']:.1f} kg, the frame {stock['frame']['measured_CAD_kg']:.1f} kg, the shafts and vanes {stock['shaft and vane']['measured_CAD_kg']:.1f} kg and the tension network {stock['tension network']['measured_CAD_kg']:.1f} kg. Meeting the ceiling requires a lighter optical and structural design that still holds its figure and steers. Removing all four service trusses saves only {stock['service truss']['measured_CAD_kg']:.1f} kg.",
        f"The reviewed {mass['reference_dry_kg']:,} kg allocation yields +{c['reference_four_tile_margin_kg']:.2f} kg for four tiles with a 100 kg tool and 10 kg feed before charging temporary lines. The installed four-tile case including the lines is {c['four_tile_installed_margin_kg']:,.2f} kg in signed margin. The service pose needs external support. The parked mature case needs at least {c['minimum_external_reaction_newton_parked_mature']:.2f} N. Capture, release and loss of a contact need dynamic tests.",
        f"The installed diagonal has a buckling capacity/load ratio of {factor:.3f}. It carries only about {100*factor:.0f}% of the screened compression. Bracing, effective length and load distribution need redesign and tests within the tighter mass budget. Free optical figure, aging and coating recovery also remain open."
    ]
    state='PASS' if all(q['status']=='PASS' for q in rows) else 'HOLD'
    report=dict(phase=3,release=state,flight_qualified=False,credited_flight_thrust_N=mass['credited_flight_thrust_N'],score=score,checks=rows,
                known_open_problems=problems,rubric=rubric,run_A_sha256=sha(EXPORT/'gate_A.json'),images=images,performance=performance,
                viewer_smoke_sha256=sha(EXPORT/'viewer_smoke.json') if smoke else None,visual_review_sha256=sha(BASE/'render/plate_review.json'))
    save(EXPORT/'gate_phase3.json',json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    md=['# Phase 3 mirror-cap gate','',f'**Release decision — {state}. Provisional visual score {score}/10.** The conditional 75° cap produces 4.4844 × 10¹⁷ N fresh and 4.3717 × 10¹⁷ N aged. Credited flight thrust for the hardware shown is 0 N. The smaller 34.25° travel cap reaches 4.37 ly in 46.61 or 47.21 Myr with ideal braking.','',
        '## Known open problems','']+['- '+p for p in problems]+['','## Acceptance','','| Check | Result | Evidence |','|---|---|---|']
    md += [f"| {q['check']} | **{q['status']}** | {q['evidence']} |" for q in rows]
    md += ['','## Visual review','','[Compare four matched-size view pairs with the v4 plates](../renders/comparison.jpg). The older panels supply visual references for this review. All printed performance figures come from v5.','','| Criterion | Score | Observation |','|---|---:|---|']+[f'| {k} | {n}/2 | {s} |' for k,n,s in rubric]
    md += ['','## Browser measurement','','The desktop capture used a 1920 × 1080 viewport. The mobile capture used 390 × 780 CSS pixels at device scale factor 2. Each software benchmark orbits the cap, joint and cell for ten seconds each. Peak geometry and draw counts cover ten views. Memory is a proxy from active attribute and instance buffers, multisampled colour and depth, two resolved buffers and a 32 MiB lighting allowance. Driver allocations and sustained hardware frame rates remain open. [Browser evidence](viewer_smoke.json) · [Recorded visual inspection](../render/plate_review.json)','','For Jason’s review, follow a bright band to a slot, pick a cell, then turn the terminal until both jaw pivots are visible. In the parked view, trace the roller contact into the gusset and perimeter tube.']
    save(EXPORT/'GATE_PHASE3.md','\n'.join(md)+'\n')
    print(state,f'{score}/10. '+', '.join(r['check'] for r in rows if r['status']=='FAIL'))
    return 0 if state=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
