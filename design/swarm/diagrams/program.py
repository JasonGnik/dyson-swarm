import numpy as np
from data import Q_
from style import *

def timeline(d):
    l=d.log; phases={r['phase']:r for r in l['phases']}; m=l['milestones']
    q=d.q; peak=d.peak
    moon=d.moon_phases['phase_3']['reference_design']
    rows=[
        ('Earth / orbital refilling',str(phases[0]['start_years'][1]),'Flight development','Project freight unaccepted'),
        ('Lunar pilot',str(phases[1]['start_years'][1]),f'{phases[1]["lunar_landed_t"]:g} t to the lunar surface','Pilot uncommissioned'),
        ('Near-Earth computer',str(m['first_near_Earth_collector'][1]),f'{l["near_Earth"]["records"][0]["packed_kg"]/1000:.2f} t packed for orbital trial','Customer uncommissioned'),
        ('Full lunar works','Undated',f'{moon["surface_installed_hardware_kg"]/1000:,.0f} t installed across {moon["campuses"]:g} campuses','No plant or freight receipts'),
        ('Mercury factory & port',str(d.epoch),f'{d.merc["reference"]["selected_districts"]["regional"]["district_kg"]/1000:,.0f} t for one regional district','No commissioned district'),
        ('First industrial power',str(d.cal['first_active_year']),f'{power(d.meter)} design load per pair','No commissioned pair'),
        ('Peak bounded fleet',str(peak['year']),f'{peak["reference"]["live_elements"]/1e6:.2f} million active pairs','No qualified capture date'),
        ('Photon cap','Undated',f'{d.dense["cap_only_baseline_N"]:.2e} N cap-only thrust','No commissioned cap')
    ]
    p=Plate('CONSTRUCTION','From Earth launch to industrial power',
       'The lunar works and the Mercury district have separate freight plans. The industrial calendar starts with a complete Mercury district.',
       'Sources  ·  LOG logistics.json  /  MOON moon.json  /  MERC mercury.json  /  ARCH capture_calendar.json. Dates are central scenarios or assumed epochs.')
    for x,s in [(54,'STAGE'),(449,'REFERENCE YEAR'),(679,'REFERENCE SCOPE'),(1115,'QUALIFIED TODAY')]:p.text(x,221,s,16,TEAL,mono=True)
    for i,(name,yr,scope,qualified) in enumerate(rows):
        y=278+i*67
        p.line([(54,y+34),(1386,y+34)],GRID,.7)
        p.text(54,y,name,24,bold=True);p.text(449,y,yr,25,TEAL,bold=True)
        p.text(679,y,scope,21,DIM);p.text(1115,y,qualified,19,DIM)
    p.compare(f'{q["live_elements"]} industrial collectors in service',f'{d.epoch} assumes the factory, power parks and port are ready')
    p.save('diagram_build_sequence')

def growth(d):
    c=d.cal; rows=c['annual']; peak=d.peak; mass=d.g
    years=np.array([r['year'] for r in rows])
    frac=np.array([r['reference']['first_sunlight_fraction_Lsun'] for r in rows])
    assert np.isclose(frac.max(),peak['reference']['first_sunlight_fraction_Lsun'],rtol=1e-8,atol=0)
    assert all(r['qualified_today']['first_sunlight_fraction_Lsun']==0 for r in rows)
    target=c['reference_end_state_dates']['contemporary_cap']['energy_positive_unconstrained']['year']
    p=Plate('CAPTURE CALENDAR','The bounded factory fleet reaches a plateau',
        'Earth freight, ore, production capacity and replacements limit how much sunlight the fleet can intercept.',
        'Sources  ·  ARCH capture_calendar.json and dense_reference_current_cap.json  /  COL industrial_generator.json  /  Musk, Dwarkesh Podcast (2026).')
    ax=p.axes(110,254,742,459)
    ax.set_yscale('log');ax.set_ylim(1e-19,1);ax.set_xlim(years[0],target+80)
    ax.plot(years,np.where(frac>0,frac,np.nan),lw=2.7,c=TEAL)
    ax.scatter([peak['year']],[peak['reference']['first_sunlight_fraction_Lsun']],s=32,color=TEAL,zorder=5)
    eta=mass['P_electric_W']/mass['P_sun_intercepted_W']
    time=np.arange(years[0],target+81);t=np.clip(time-d.log['milestones']['first_near_Earth_collector'][1],0,mass['lifetime_yr'])
    for rate,color in zip(d.rates,(BLUE,AMBER)):
        ref=(rate*Q_(t,'yr')).to('W').magnitude/(eta*d.lum)
        ax.plot(time,np.where(ref>0,ref,np.nan),c=color,ls='--',lw=1.65)
    # Owner milestones use an unshadowed inner-lane proxy. Only the last diamond uses the exterior optical solution.
    for s in c['unbounded_sensitivities'][:-1]:
        ax.scatter(s['year'],s['owner_nominal_target'],marker='D',facecolors=BG,edgecolors=PINK,s=41,zorder=4)
    ax.scatter(target,d.dense['first_photospheric_fraction'],marker='D',facecolors=PINK,edgecolors=PINK,s=48)
    ax.set_yticks(np.power(10.,np.arange(-18,1,3)));ax.grid(color=GRID,lw=.55)
    ax.set_xlabel('Calendar year',fontsize=13)
    for sp in ax.spines.values():sp.set_color(GRID)
    p.text(109,217,'FRACTION OF THE SUN’S LIGHT INTERCEPTED',16,TEAL,mono=True)
    x=900
    p.text(x,222,'ANNUAL CAPACITY ADDITIONS',16,TEAL,mono=True)
    for i,(rate,where,col) in enumerate(zip(d.rates,('Earth launch','Lunar launch'),(BLUE,AMBER))):
        y=263+i*37;p.line([(x,y),(x+34,y)],col,2,'--');p.text(x+48,y,f'{where}   ·   {power(rate.to("W/year").magnitude)}/yr',21,bold=True)
    p.text(x,355,f'Illustrative steady additions at {eta:.1%} PV efficiency\nand {mass["lifetime_yr"]:g}-year replacement life.',19,DIM)
    p.line([(x,406),(1386,406)],GRID)
    p.text(x,438,'UNCONSTRAINED DATES',16,PINK,mono=True)
    markers=[(s['owner_nominal_target'],s['year']) for s in c['unbounded_sensitivities'][:-1]]+[(d.dense['first_photospheric_fraction'],target)]
    for i,(v,year) in enumerate(markers):
        yy=478+i*36;suffix='   exterior rings' if i==len(markers)-1 else '   inner-lane proxy'
        p.text(x,yy,f'{v*100:.3g}%{suffix}',20);p.text(1384,yy,str(year),22,PINK,bold=True,ha='right')
    p.text(x,662,'Diamonds remove production limits. The filled\ndiamond uses the simulated first-light capture.',19,DIM)
    p.text(54,784,f'The green curve tracks the bounded reference. Its ledger extends to {years[-1]}. Zero qualified capture falls outside the log axis.',19,DIM)
    p.compare(f'{d.q["first_sunlight_fraction_Lsun"]:g} solar capture · no milestone year',f'Peak {peak["reference"]["first_sunlight_fraction_Lsun"]:.2e} in {peak["year"]} · 10% remains unreached')
    p.save('diagram_growth')
