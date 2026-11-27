"""Compose one v4 overview plate from the orthographic Cycles render."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

here=Path(__file__).resolve().parent
data=json.loads((here.parents[3]/'swarm/massdriver/accelerator/system/out/accelerator_system.json').read_text())['mercury']
site=next(d for d in data['first_site_designs'] if d['groups_per_branch']==data['selected_groups_per_branch'])
case=next(c for c in data['thermal_cases'] if c['sink_K']==350 and c['demand']=='fixed_18_sets')
paper='#0e1b28'
card='#152735'
line='#344754'
white='#e5ecef'
muted='#a7bac6'
mint='#80d7c7'
ochre='#e2ad76'
im=Image.new('RGB',(1920,1080),paper)
d=ImageDraw.Draw(im)
def label(x,y,s,size,color=white,face='regular'):
    f={'regular':'DejaVuSans','bold':'DejaVuSans-Bold','mono':'DejaVuSansMono'}[face]
    d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+f+'.ttf',size),fill=color)
def rule(x,y,xx):
    d.line((x,y,xx,y),fill=line,width=2)

label(54,34,'JASON KING   /   STELLAR ENGINE & DYSON SWARM',20,mint,'mono')
label(1420,34,'DESIGN REVIEW  /  27 NOV 2026',20,muted,'mono')
rule(54,78,1866)
label(50,99,'Mercury export terminal',60,white,'bold')
label(55,178,'First-site freight utilities sized for one branch offline and one cooling group unavailable.',26,muted)
d.rectangle((54,251,1224,932),fill=card,outline=line,width=2)
d.rectangle((1248,251,1866,932),fill=card,outline=line,width=2)
label(82,277,'SURFACE UTILITIES   /   OBLIQUE VIEW',18,mint,'mono')
hero=Image.open('/tmp/md2-study/md2_hero.png').convert('RGBA')
box=hero.getchannel('A').getbbox()
hero=hero.crop(box)
hero.thumbnail((1090,496),Image.Resampling.LANCZOS)
im.paste(hero,(639-hero.width//2,574-hero.height//2),hero)
rule(82,837,1194)
for x,color,text in [(86,'#64b1b8','Radiator fields'),(405,'#cbd9df','Receiving bays'),(752,'#d78a4a','Handling carts')]:
    d.rectangle((x,869,x+21,890),fill=color)
    label(x+34,862,text,22,white)
label(1280,276,'WARM-SINK CASE   /   350 K',18,mint,'mono')
label(1277,327,f"{site['utility_t']:.0f} t",61,white,'bold')
label(1281,409,'Installed utility equipment',25,muted)
rule(1280,474,1834)
label(1280,506,'Available radiator faces',24,white,'bold')
label(1280,551,'120 installed across two branches',22,muted)
label(1280,590,'40 available during both outages',22,muted)
n=case['active_panel_count']
for i in range(40):
    x=1280+14*i
    d.rectangle((x,649,x+10,684),fill=mint if i<n else ochre)
label(1280,699,f'{n} required',20,mint,'mono')
label(1660,699,f'{40-n} spare',20,ochre,'mono')
rule(1280,759,1834)
label(1280,790,f"{case['t_yr']:.1f} t/year",37,white,'bold')
label(1280,848,'Fixed freight demand, 18 service sets',22,muted)
rule(54,990,1866)
label(55,1013,'UNVERIFIED CONCEPT CAD  /  v4',19,ochre,'mono')
label(1145,1013,'Surface utilities only. Qualified exports  0 t/year.',20,muted)
im.save(here/'mercury_service_overview.png')
im.resize((960,540),Image.Resampling.LANCZOS).save('/tmp/md2-study/plate-check.png')
