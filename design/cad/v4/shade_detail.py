"""Angel reference flyer in metres. Packaging, web pitch and fittings are illustrative.

Optical disk, 1.4 µm screen, 3.6 µm added web, 100 µm tab envelope and
2% movable area are design targets from Angel (2006), doi:10.1073/pnas.0608163103.
Only scratch render meshes have exaggerated Z.
"""
import math
from pathlib import Path
import numpy as np
from antenna_export import I, Model, pose, write_glb
from v4_params import SHADE, ledger

L = ledger('calcs/out/01_mirrors.json')['earth_sunshade']
D = SHADE['flyer_optical_diameter_m']
R = D/2
A = math.pi*R**2
M = A*SHADE['areal_density_g_m2']/1000
N = math.ceil(L['area']['value']/A)
WORK = Path('/tmp/cad1-review/assets')
FILM, WEB, TAB = 1.4e-6, 3.6e-6, 100e-6
RELIEF = 40
EAR_LENGTH = .10
EAR_WIDTH = math.pi*D/60
MIRROR_WIDTH = .0125
MIRROR_LENGTH = .02*A/(3*16*MIRROR_WIDTH)
WEB_SIDE = .020  # ASSUMPTION, coarse web topology for inspection
WEB_WIDTH = .000090
RIM_WIDTH = .00040
WEB_DRAW_WIDTH = 16
ROOT = R-.001
CLOCK = math.radians(15)


def web(m):
    """Clip unique edges of the supporting honeycomb to the inside of the rim."""
    seen = set()
    reach = math.ceil(R/WEB_SIDE)+2
    for i in range(-reach,reach+1):
        for j in range(-reach,reach+1):
            center = WEB_SIDE*np.array([1.5*i,math.sqrt(3)*(j+.5*(i%2))])
            corners = [center+WEB_SIDE*np.array([math.cos(k*math.pi/3), math.sin(k*math.pi/3)])
                       for k in range(6)]
            for start,end in zip(corners,corners[1:]+corners[:1]):
                key = tuple(sorted((tuple(start.round(8)),tuple(end.round(8)))))
                if key in seen:
                    continue
                seen.add(key)
                delta = end-start
                length = np.linalg.norm(delta)
                direction = delta/length
                along = -start@direction
                gap = (R-RIM_WIDTH/2)**2 - (start@start-along**2)
                if gap<=0:
                    continue
                lo,hi = max(0,along-math.sqrt(gap)), min(length,along+math.sqrt(gap))
                if hi<=lo:
                    continue
                mid = start+(hi+lo)/2*direction
                m.box((*mid,FILM+WEB/2),(hi-lo,WEB_WIDTH,WEB),'Web land','turquoise',
                      False,math.atan2(delta[1],delta[0]))


def make():
    m = Model()
    m.group = '01 Screen'
    m.rod((0,0,0),(0,0,FILM),R,'Refracting film envelope','screen',True,240)
    m.group = '02 Web and edge'
    web(m)
    m.ring((0,0,FILM+WEB/2),R-RIM_WIDTH,R,WEB,'Bonded edge land','graphite',n=240)
    for r in (R-.00031,R-.00015):
        m.ring((0,0,FILM+WEB-.15e-6),r,r+.00008,.30e-6,
               'Embedded inter-ear trace','trace',n=240)
    for i in range(3):
        m.frame = pose(ang=CLOCK+i*math.tau/3)
        m.group = f'03 Tab {i+1} substrate'
        m.box((ROOT+EAR_LENGTH/2,0,12e-6),(EAR_LENGTH,EAR_WIDTH,24e-6),
              'Fixed substrate','amber')
        for sign in (-1,1):
            y=sign*EAR_WIDTH*.45
            m.box((R-.003,y,4e-6),(.012,.0022,8e-6),'Laminated root overlap','graphite')
            m.box((ROOT+.048,y,27e-6),(.094,.00050,6e-6),'Address bus','copper')
            m.box((ROOT+.094,y*.65,27e-6),(.001,.009,6e-6),'Bus fan-in','copper')
        m.group = f'04 Tab {i+1} mirror banks'
        for k in range(8):
            x=ROOT+.003+MIRROR_LENGTH/2+k*(MIRROR_LENGTH+.00022)
            for sign in (-1,1):
                y=sign*.0066
                m.box((x,y,33e-6),(MIRROR_LENGTH,MIRROR_WIDTH,18e-6),
                      'Electrostatic mirror bank envelope','silver' if k%2 else 'film_b')
                for row in range(3):
                    m.box((x,y+(row-1)*.0036,42.5e-6),(MIRROR_LENGTH,.00012,1e-6),
                          'Representative radial torsion rows','graphite',False)
        m.group=f'05 Tab {i+1} instruments'
        for side in (-1,1):
            y=side*.0093
            m.box((ROOT+.09,y,48e-6),(.014,.009,48e-6),'Photovoltaic strip','receiver')
            for k in range(5):
                m.box((ROOT+.085+k*.0025,y,72.5e-6),(.00018,.008,1e-6),'Collector finger','trace',False)
        m.box((ROOT+.09,0,39e-6),(.015,.008,30e-6),'Readout island','graphite')
        # Opposite-looking tracker apertures occupy a tab tip, clear of the disk.
        for z in (70e-6,0):
            m.ring((ROOT+.096,0,z),.0016,.0027,30e-6,'Tracker field stop','ivory',n=30)
            m.rod((ROOT+.096,0,z-1e-6),(ROOT+.096,0,z+1e-6),.0016,'Tracker window','sapphire')
    return m


def display(explode=False):
    """Scale the assembled Z coordinate including component offsets exactly once."""
    def transform(group,name,kind,d,T):
        if name=='Web land':
            d=(d[0],WEB_DRAW_WIDTH*d[1],d[2])
        T[2,:] *= RELIEF
        if explode:
            dz={'01':-.040,'02':.006,'03':.028,'04':.053,'05':.076}
            T[2,3] += dz[group[:2]]
        return d,T
    return transform


def main():
    WORK.mkdir(parents=True,exist_ok=True)
    m=make()
    assert N==L['idealized_flyer_count']
    m.export('shade_flyer_v4','L1 distributed-control refracting flyer',{
        'basis':'Angel 2006 Fig. 4 and Case S earth_sunshade ledger',
        'single_flyer_mass_kg':M,'single_optical_area_m2':A,'count':N,
        'projected_mirror_area_m2':3*16*MIRROR_WIDTH*MIRROR_LENGTH,
        'mass_items_kg':{'optical film (Angel approximate)':.0004,
                         'remaining allowance, web, edge and three instrument tabs':M-.0004},
        'mass_status':'Residual is a budget, not a weighed component bill.',
        'ear_carrier_area_fraction':3*EAR_LENGTH*EAR_WIDTH/A,
        'film_thickness_m':FILM,'web_added_height_m':WEB,
        'earth_shade_ledger':L,'render_relief_factor':RELIEF,'render_web_width_factor':WEB_DRAW_WIDTH,
        'geometry':'STEP/STL/GLB true dimensions. Repeated honeycomb and registration marks mesh-only. MEMS banks are packaging envelopes. No optical microstructure resolve.'})
    write_glb(m.scene(display()),WORK/'shade_display.glb')
    write_glb(m.scene(display(True)),WORK/'shade_exploded.glb')
    ear=m.scene(display(),select=lambda g:'Tab 1' in g)
    write_glb(ear,WORK/'shade_ear.glb')


if __name__=='__main__':
    main()
