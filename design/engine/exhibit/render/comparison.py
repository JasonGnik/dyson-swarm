"""Four matched-size view pairs for the visual review."""
from pathlib import Path
from PIL import Image,ImageDraw
from letterpress import font,ink,muted,gold
base=Path(__file__).resolve().parents[1]
pairs=[('engine_over_sun','cap_tilted','Cap silhouette and reflected light'),('bay_closeup','panel_hero','Fold, vane banks and inspection scale'),('edge_joint_exploded','panel_exploded','Service access and separated parts'),('carriage','panel_service','Rail contact and material recovery')]
sheet=Image.new('RGB',(1920,2372),'#101b24')
d=ImageDraw.Draw(sheet)
for x,title in [(44,'Case S v5  /  exhibit'),(982,'v4 artwork  /  visual reference')]:
    d.text((x,20),title,font=font('serif',45),fill=ink)
for i,(current,old,desc) in enumerate(pairs):
    y=101+i*562
    for x,p in [(44,base/'renders'/(current+'.png')),(982,base.parents[1]/'cad/v4/renders'/(old+'.png'))]:
        im=Image.open(p).convert('RGB');im.thumbnail((892,502),Image.Resampling.LANCZOS);sheet.paste(im,(x,y))
    d.text((44,y+506),desc,font=font('sans',22),fill=gold)
    d.text((982,y+506),old.replace('_',' '),font=font('sans',22),fill=muted)
sheet.save(base/'renders/comparison.jpg',quality=91)
