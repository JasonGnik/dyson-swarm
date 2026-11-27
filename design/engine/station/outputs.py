"""Station survey, machine-readable handoff and report figures."""
from dataclasses import asdict, replace
from math import degrees, asin, pi, tan, radians
import json
import os

from model import (
    AU, Design, HERE, OPTIONS, R, balanced_electric_commands,
    dispatch, evaluate, helium_screen,
)
import numpy as np


def summary(row):
    result = {k: v for k, v in row.items() if not isinstance(v, dict)}
    if 'nominal' in row:
        for key in ('nominal', 'peak'):
            for field in ('beam_W', 'warm_W', 'hot_W'):
                result[key+'_'+field] = row[key][field]
        result['mass_kg'] = row['mass_kg']
    return result


def plot_survey(rows, balanced, out):
    import matplotlib.pyplot as plt
    colors = {'electric':'#00787a', 'fusion':'#ae5516', 'hybrid':'#74479b', 'balanced':'#192e48'}
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.6), layout='constrained')
    metrics = [('acceleration_north_m_s2','Solar acceleration magnitude (m/s²)'),
               ('N_per_nominal_beam_W','Escaping thrust / incident operating power (N/W)'),
               ('sized_mass_kg','Sized hardware mass (kg)'),
               ('nominal_beam_W','Incident operating power (W)')]
    for ax, (field, label) in zip(axes.flat, metrics):
        for option in (*OPTIONS,'balanced'):
            seq = balanced if option == 'balanced' else [r for r in rows if r['mode']==option]
            seq = [r for r in seq if r['gross_kg_s']==1e12 and field in r]
            ax.loglog([r['station_allocation_W'] for r in seq], [abs(r[field]) for r in seq],
                      color=colors[option], lw=2, ls='--' if option=='balanced' else '-',
                      label='Electric, mass balanced' if option=='balanced' else option.capitalize()+', weight omitted')
        ax.set(xlabel='Station peak allocation (W)', ylabel=label, xlim=(1e19,1.1e25))
        ax.grid(True, which='major', alpha=.25)
    axes[0,0].axhline(1.411e-13,color='#888',ls=':',label='Slotted cap magnitude')
    axes[0,0].legend(fontsize=8)
    fig.suptitle('Station trades at 10¹² kg/s gross lift  |  100 km/s arrival',fontsize=15)
    fig.savefig(out/'power_trade.png',dpi=160)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(12,5.5),layout='constrained')
    for q in (1e9,1e10,1e11,1e12,1e13,1e14):
        seq = [r for r in rows if r['gross_kg_s']==q and r['mode']=='electric' and 'nominal_beam_W' in r]
        axes[0].loglog([r['station_allocation_W'] for r in seq],
                       [r['escaping_N'] for r in seq],label=f'{q:.0e} kg/s')
    axes[0].set(xlabel='Peak allocation (W)',ylabel='Escaping thrust (N)',title='Electric command with weight omitted')
    axes[0].legend(fontsize=8,ncol=2)
    for option in OPTIONS:
        seq=[r for r in rows if r['station_allocation_W']==1e25 and r['mode']==option and 'sized_mass_kg' in r]
        axes[1].loglog([r['gross_kg_s'] for r in seq],[r['sized_mass_kg'] for r in seq],
                       'o-',color=colors[option],label=option.capitalize()+', weight omitted')
    seq=[r for r in balanced if r['station_allocation_W']==1e25 and 'sized_mass_kg' in r]
    axes[1].loglog([r['gross_kg_s'] for r in seq],[r['sized_mass_kg'] for r in seq],
                   's--',color=colors['balanced'],label='Electric, mass balanced')
    axes[1].set(xlabel='Gross lift (kg/s)',ylabel='Sized hardware mass (kg)',title='Hardware at a 10²⁵ W allocation ceiling')
    axes[1].legend(fontsize=8)
    for ax in axes:
        ax.grid(True,which='major',alpha=.25)
    fig.savefig(out/'flow_trade.png',dpi=160)
    plt.close(fig)


def schematic(out):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Arc
    fig,(ax,cell)=plt.subplots(1,2,figsize=(13,5),layout='constrained')
    for a in (ax,cell):
        a.set(xlim=(0,10),ylim=(0,7),aspect='equal')
        a.axis('off')
    def arrow(a,start,end,col):
        a.annotate('',end,start,arrowprops=dict(arrowstyle='-|>',color=col,lw=2))
    ax.set_title('Polar section  ·  north is to the right')
    ax.add_patch(Circle((1,3.5),.65,color='#f1ac3e'))
    ax.text(1,2.45,'Sun',ha='center')
    ax.plot([4.7,4.7],[2.9,4.1],lw=6,color='#144d59')
    ax.text(4.8,4.5,'Intake at 0.4 AU',ha='left')
    arrow(ax,(1.7,3.75),(4.5,3.75),'#167a7d')
    ax.text(2.95,4.02,'Lifted plasma',ha='center')
    arrow(ax,(4.5,3.2),(1.72,3.2),'#ad581d')
    ax.text(2.95,2.73,'Return to disk',ha='center')
    arrow(ax,(4.95,3.5),(9.8,3.5),'#167a7d')
    ax.text(7.2,3.82,'Escaping exhaust',ha='center')
    for ang1,ang2 in [(7,50),(-50,-7)]:
        ax.add_patch(Arc((1,3.5),15.3,9,theta1=ang1,theta2=ang2,color='#656379',lw=4))
    ax.text(5.7,1.05,'0.688 AU cap\naxial opening',ha='center')
    arrow(ax,(3.0,5.9),(4.55,4.15),'#74559d')
    ax.text(2.3,6.12,'DS-10 optical feed',ha='center')
    ax.text(.2,.25,'Schematic distances and cone widths',fontsize=8,color='#555')
    cell.set_title('One collection sector  ·  repeated locally')
    def box(x,y,w,h,label,color):
        cell.add_patch(Rectangle((x,y),w,h,facecolor=color,edgecolor='#364a51'))
        cell.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=9)
    box(.3,4.6,3.3,1.3,'Laser PV + DC bus\n1.064 µm','#ede6f3')
    box(.3,2.1,3.3,1.3,'Canted REBCO loops\nram capture / brake','#d9ecea')
    box(4.6,2.1,4.8,1.3,'10 local paired jet channels\n+ 2 isolated return spares','#d9ecea')
    box(4.6,4.6,4.8,1.3,'Independent radiator flyers\n320 K water / 1000 K sodium','#f5e7d6')
    arrow(cell,(3.62,2.75),(4.53,2.75),'#167a7d')
    arrow(cell,(2,4.55),(4.8,3.47),'#74559d')
    arrow(cell,(6.6,3.47),(6.6,4.54),'#ad581d')
    cell.text(7,4.02,'local fluid loop',fontsize=8)
    cell.text(5,.8,'Fusion variants insert an H/He separator and burner.\nEach fast trip acts within its own paired segment.',ha='center',fontsize=9)
    fig.savefig(out/'station_section.png',dpi=170)
    plt.close(fig)


def generate():
    out = HERE/'out'
    out.mkdir(exist_ok=True)
    from tempfile import TemporaryDirectory
    os.environ.setdefault('MPLBACKEND','Agg')
    d = Design()
    allocations = np.logspace(19,25,37)
    rows, balanced = [], []
    samples = {}
    for q in np.logspace(9,14,11):
        candidates = balanced_electric_commands(q,d)
        for p in allocations:
            for mode in OPTIONS:
                rows.append(summary(evaluate(q,p,mode,d)))
            best = dispatch(candidates,p)
            balanced.append(summary(best) if best else dict(mode='electric',gross_kg_s=q,
                            station_allocation_W=p,status='no mass-balanced command on sampled speed grid'))
        if q==1e12:
            samples['balanced_electric'] = dispatch(candidates,1e25)
            samples['min_return_speed_sensitivity'] = {
                str(s): (r['escaping_N'] if (r:=dispatch([x for x in candidates if x['return_m_s']>=s-.01],1e25)) else None)
                for s in (1000,3000,5000,10000,30000,50000)}
    samples['light_frame'] = {m:evaluate(1e12,1e25,m,d) for m in OPTIONS}
    samples['helium_confinement_trial'] = helium_screen(samples['light_frame']['fusion']['fusion_W'])
    samples['reionization_sensitivity'] = {}
    for fraction in (0., .01, .1, 1.):
        best=dispatch(balanced_electric_commands(1e12,replace(d,reionized_fraction=fraction)),1e25)
        samples['reionization_sensitivity'][str(fraction)] = best['escaping_N'] if best else None
    samples['arrival_sensitivity'] = {}
    for v in (4e4,1e5,405506.645):
        scenario=replace(d,arrival_m_s=v)
        best=dispatch(balanced_electric_commands(1e12,scenario),1e25)
        samples['arrival_sensitivity'][str(v)]=dict(
            balanced=summary(best) if best else None,
            light_frame={m:summary(evaluate(1e12,1e25,m,scenario)) for m in OPTIONS})
    ref=samples['balanced_electric']
    interface=dict(wavelength_m=1.064e-6,receiver_location='distributed about north pole at 0.4 AU',
                   peak_incident_flux_W_m2=d.incident_flux_W_m2,face_to_bus_efficiency=d.receiver_eff,
                   area_normal_to_feeds_m2_per_incident_W=1/d.incident_flux_W_m2,
                   direct_sunlight_to_incident_range=[.10,.25],scope='station only; separately allocate lift',
                   trial_beam_axial_momentum='zero net assumed; verify against actual feed and IR directions',
                   reference_peak_incident_W=ref['peak']['beam_W'],reference_area_m2=ref['receiver_area_m2'],
                   reference_continuous_incident_W=ref['nominal']['beam_W'],
                   maximum_single_face_inside_5deg_W=pi*(R*tan(radians(5)))**2*d.incident_flux_W_m2,
                   clear_cap_half_angle_deg=5.,trial_min_jet_hole_deg=degrees(asin(ref['cap_hole_radius_m']/(.688*AU))),
                   cap_reserved_radius_m=.688*AU*np.sin(radians(5)))
    result=dict(schema_version=1,design=asdict(d),definitions={
        'light_frame':'command optimized with zero supported weight, then hardware weighed and return capacity checked',
        'mass_balanced':'separately sized electric command including all budgeted weight, not a fault qualification',
        'sized_mass_kg':'mass of named hardware only; excludes unqualified fusion core, routing and maintenance inventory',
        'missing_curve_values':'outside light-frame power envelope or no balanced solution on the speed grid',
        'sign':'positive north for velocity; northbound mass has negative solar acceleration',
        'reference_gross_kg_s':1e12}, ds10=interface, reference=samples,light_frame_sweep=rows,
        mass_balanced_electric_sweep=balanced)
    (out/'station_mass_budget.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with TemporaryDirectory(dir=HERE) as cache:
        os.environ['MPLCONFIGDIR'] = cache
        plot_survey(rows,balanced,out)
        schematic(out)
