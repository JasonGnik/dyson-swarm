"""A six-stage poster with independently dated reference scenarios and signed qualification."""
import numpy as np
from PIL import Image, ImageOps
from style import *
from data import RENDERS as CAD_RENDERS

def story_assets():
    names=dict(earth='logistics_fleet_lineup',moon='moon_base_hero',mercury='mercury_mass_driver_hero',compute='collector_compute_host')
    return {stage:next(candidate for candidate in (name,name+'_r2',name+'_r1')
                       if (CAD_RENDERS/(candidate+'.png')).is_file()) for stage,name in names.items()}

def thumbnail(name,box):
    with Image.open(CAD_RENDERS/(name+'.png')) as im:
        w,h=im.size
        return im.convert('RGB').crop(tuple(round(v*(w if i%2==0 else h)) for i,v in enumerate(box)))

def story(d):
    p=WidePlate(2180,1090,'The project, in six stages','From a rocket launch to a moving star',
        'Earth starts the industry. The swarm powers local work. A separate mirror cap uses sunlight itself to push the Sun.')
    flight=d.log['phases'][1];moon=d.moon_phases['phase_3']['reference_design']
    peak=d.peak;work=peak['reference'];region=d.merc['reference'];firm=d.q
    raw=Image.fromarray(d.hero_geometry).convert('RGBA')
    bg=Image.new('RGBA',raw.size,BG);bg.alpha_composite(raw)
    w,h=bg.size
    def context(box):
        return bg.convert('RGB').crop(tuple(round(v*(w if i%2==0 else h)) for i,v in enumerate(box)))
    cards=[
        ('Earth / Starship','Launch the first factory hardware.',
         thumbnail(d.story_assets['earth'],(.245,.309,.445,.675)),f'{flight["lunar_landed_t"]:g} tonnes',
         'landed lunar pilot budget',f'{flight["start_years"][1]} · first lunar campaign','No project cargo accepted'),
        ('Moon base','Turn local rock into useful stock.',
         thumbnail(d.story_assets['moon'],(.075,.23,.673,.80)),f'{moon["surface_installed_hardware_kg"]/1000:,.0f} tonnes',
         'of installed mature works','Mature works undated','No commissioned surface works'),
        ('Mercury factory','A mass driver would send out cargo.',
         thumbnail(d.story_assets['mercury'],(.035,.25,.729,.825)),f'{region["terminal"]["annual_cargo_kg"]/1000:,.0f} t/year',
         'first district’s port demand',f'{d.epoch} · district assumed ready','No qualified launch service'),
        ('Collector swarm','Deploy solar generators in rings.',
         context((.01,.44,.99,.91)),f'{work["live_elements"]/1e6:.1f} million',
         'active pairs at bounded peak',f'{d.cal["first_active_year"]} · first operating pair',f'{firm["live_elements"]} commissioned collectors'),
        ('Compute / factories','Use the electricity where it is made.',
         thumbnail(d.story_assets['compute'],(.04,.30,.697,.749)),power(work['compute_mean_W']),
         'average compute load at peak',f'{peak["year"]} · peak fleet year',f'{power(firm["compute_mean_W"])} commissioned compute'),
        ('Shkadov photon cap','Push the Sun and its bound planets.',
         context((.18,.095,.81,.657)),f'{d.dense["cap_only_baseline_N"]/1e17:.2f} × 10¹⁷ N',
         'from reflected light, cap alone','Cap commissioning undated','No operating stellar engine')]
    xs=np.linspace(54,1800,6)
    width=321
    for i,(x,card) in enumerate(zip(xs,cards)):
        title,caption,img,number,metric,date,status=card
        p.text(x,282,title,33,INK,bold=True)
        # Letterbox to protect all hardware in the selected crop.
        tile=ImageOps.pad(img,(642,350),method=Image.Resampling.LANCZOS,color=BG)
        p.ax.imshow(tile,extent=(x,x+width,496,321),aspect='auto',zorder=.5)
        p.text(x,540,caption,19,DIM)
        p.line([(x,584),(x+width,584)],TEAL,1.8)
        p.text(x,624,'REFERENCE',17,TEAL,mono=True)
        p.text(x,677,number,39,INK,bold=True)
        p.text(x,720,metric,21,DIM)
        p.text(x,767,date,20,TEAL,bold=True)
        p.line([(x,806),(x+width,806)],GRID)
        p.text(x,844,'QUALIFIED TODAY',17,MUT,mono=True)
        p.text(x,887,status,21,INK,bold=True)
        if i<5:
            edge=x+width+10;p.line([(edge,411),(edge+11,411)],MUT)
            p.line([(edge+7,407),(edge+11,411),(edge+7,415)],MUT)
    p.line([(54,940),(2126,940)],GRID)
    p.text(55,978,'Freight assumptions',21,AMBER,bold=True)
    p.text(280,978,'The Moon and Mercury have separate supply plans. Neither mass driver has qualified a cargo delivery.',21,DIM)
    p.text(55,1014,'Power assumptions',21,AMBER,bold=True)
    p.text(280,1014,f'At peak fleet size, factories have {power(work["local_factory_available_mean_capacity_W"])} of local capacity and receive {power(work["factory_swarm_W"])} from the swarm. The cap needs no electrical feed.',21,DIM)
    p.text(55,1057,'Sources  ·  LOG logistics.json  /  MOON moon.json  /  MERC mercury.json  /  ARCH capture_calendar.json, dense_reference_current_cap.json. CAD thumbnails illustrate concepts.',17,MUT)
    p.save('diagram_story')
