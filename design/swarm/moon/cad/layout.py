"""Place equipment on the published court grid. Intra-court positions are illustrative."""
from source import ROWS,PARTS,DEPOT,TOWERS,CENTERS

def grid(count,x,y,cols,dx,dy,z=0):
    rows=(count+cols-1)//cols
    return [(x+(i%cols-(cols-1)/2)*dx,y+(i//cols-(rows-1)/2)*dy,z) for i in range(count)]

def campus(names):
    c=CENTERS;g={}
    def place(i,center,cols,dx,dy,z=0):
        x,y=center;g[i]=grid(ROWS[i]['per_campus'],x,y,cols,dx,dy,z)
    place(0,(-103,78),5,5,4);place(1,(-77,78),5,5.3,4)
    place(2,c['ore'],3,5.2,4);place(3,(-94,64),3,4,4)
    rx,ry=c['mre']
    groups=[(rx+side*16+(j-3)*3.65,ry+(r-.5)*6.5) for side in (-1,1) for r in range(2) for j in range(7)]
    g[4]=[(x+(j-1.5)*.85,y+(k-.5)*.83,0) for x,y in groups for k in range(2) for j in range(4)]
    g[5]=[(x,y+1.83,0) for x,y in groups]
    place(6,(rx,ry-8.2),4,12,5)
    place(7,c['retort'],4,2.8,4.5);place(8,(-64,21),2,5,4)
    place(9,(-52,10),1,4,4);place(10,(-51,18),1,3,4)
    place(11,(-22,14),2,4.6,4);place(12,(-12,16),2,5.3,4)
    place(13,(-13,7),2,5.4,4);place(14,(22,49),1,4,4)
    place(15,(23,42),1,4,4);place(16,(28,46),2,3.4,3)
    place(17,(24,1),1,9,6);place(18,(43,42),4,2.8,2,.18)
    place(19,(40,35),1,4,3);place(20,(43,42),1,4,4)
    place(21,(37,-3),3,8,5);place(22,(45,6),1,6,3)
    place(23,(76,16),2,5,4);place(24,c['gas'],4,3,3.6)
    # District utility parcels: forty 20-mast sectors in a schematic perimeter arrangement.
    sectors=[(x,y) for y in (-510,510) for x in range(-720,721,120)]+[(x,y) for x in (-970,970) for y in range(-420,421,140)]
    sectors=[(x,-136 if y==-510 and abs(x)<=120 else y) for x,y in sectors]
    assert len(sectors)==40
    g[25]=[(x+sg*33+(col-2)*9,y+(r-.5)*13,0) for x,y in sectors for sg in (-1,1) for r in range(2) for col in range(5)]
    g[26]=g[25];g[27]=[(x,y+16,0) for x,y in sectors]
    place(28,c['power'],13,2.30,2.45);place(29,(84,68),4,4,4)
    heat=c['heat'];place(30,heat[:2],25,3,4.6);place(31,heat[2:],22,3,4.6)
    g[32]=grid(4,heat[0],heat[1]+30,4,12,4)+grid(4,heat[2],heat[3]+26,4,12,4)
    g[33]=grid(20,heat[0],heat[1]+.2,2,40.5,4.6,-.22)+grid(20,heat[2],heat[3]+.2,2,40.5,4.6,-.22)
    place(34,(0,-22),5,5.2,4);place(35,(43,-17),3,12,9)
    place(36,c['pad'],32,.5,.5,-.06);place(37,(350,-193),4,4.3,2)
    g[38]=[(36,2,0),(-65,12,0),(-15,12,0),(41,34.8,0)]
    place(39,(-13,83),40,1.1,1.1,-.25);place(40,(52,-35),12,.6,.4,-.065)
    place(41,(80,-42.8),2,6,3);place(42,c['freight'],10,2.15,2.0)
    g[43]=[(-82,70,0),(76,71,0),(92,-47,0),(23,-102,0),(350,-164,0)]
    place(44,(-14,29),6,2.4,2.3);place(45,(10,-20),5,2.5,2.4)
    place(46,(100,65),2,2.4,2);place(47,(86,44),4,3.6,3)
    result=[]
    for i,n in enumerate(names):
        assert len(g[i])==ROWS[i]['per_campus'],n
        result.extend((n,p) for p in g[i])
    return result

def pilot(bindings):
    points={'P tracker':TOWERS,'P battery':grid(5,8,-50.7,5,2.10,1)+grid(4,8,-53.3,4,2.10,1),
            'P digger':[(-4,-70,0)],'P hauler':[(1,-70,0)],'P rover':[(.5,-64,0)],'P ramp':[(-6,-62,0)],
            'P gantry':[(6,-64,0)],'P relay':[(16,-54,0)],'P node':[(22,-73,0),(16,-52,0),(*TOWERS[11][:2],TOWERS[11][2])],
            'P oxygen':[(5,-85,0)],'P warm':grid(4,-8,-96,2,3.55,5.1),'P cold':grid(10,28,-100,5,3.55,5.1),
            'P stillage':grid(2,29,-72,2,1.7,1),'P scale':[(29,-75,0)],'P test furnace':[(5,-73,0)],
            'P screen':[(9,-69.5,0)],'P kiln':[(12,-70.2,0)],'P anneal':[(15,-70,0)],'P canopy':[(20,-76,0)],
            'P coupon bench':[(20.5,-75.65,.17)],'P drawer':[(18.80,-76.3,.17)],'P repair':[(23,-70.5,0)]}
    loc={'feeder reel':(14,-54,2,1.3,1.3),'fiber reel':(13,-56,2,1,1),'converter':(6,-55.7,2,1.7,1),
         'starter':(10,-55.7,1,1,1),'assay kit':(1.7,-64,1,1,1),'feed screw':(10.8,-69.6,1,1,1),
         'liner':(8.5,-71.1,6,.42,.3),'die':(12,-72,2,.7,.6),'plinth':(12,-70.2,4,.408,.27),
         'ballast':(24.7,-71,2,.24,.21),'paver':(6,-64,6,.4,.25),'shoe':(6,-64,2,2.85,2.3),
         'PSU':(5,-72,2,.7,1),'gas skid':(6.5,-85,1,1,1),'loop':(12,-91,2,2,1),
         'tube branch':(12,-92.4,1,1,.7),'spare cartridge':(8.5,-74,4,.36,1),'locker':(13,-77,4,1.1,1)}
    for n,rs in bindings.items():
        if n not in points:
            x,y,cols,dx,dy=loc[n[2:]]
            points[n]=grid(PARTS[rs[0]]['count'],x,y,cols,dx,dy,-.10 if n in ('P shoe','P paver','P plinth') else 0)
    return [(k,p) for k,pp in points.items() for p in pp]

def depot(keys):
    points=[grid(4,0,0,2,2.65,2),[(-2,2,0),(2,2,0)],[(-2,3.4,0)],[(0,-3,0)],
            [(-5.2,0,.9)],[(4.3,-1.55,1.0),(4.3,1.6,1.0)],[(.5,3,0)]]
    return [(n,p) for n,ps,r in zip(keys,points,DEPOT,strict=True) for p in ps]
