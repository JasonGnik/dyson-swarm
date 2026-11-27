"""Reciprocal, diffuse two-face radiation model of the specified rectangular surfaces (SI)."""
import math
import numpy as np
from numba import njit
from scipy.constants import Stefan_Boltzmann as SIGMA
from scipy.linalg import lu_factor, lu_solve
from scipy.stats import qmc


def geometry(cant, jam=False):
    blocks, names, centres, areas = [], [], [], []
    def add(kind, centre, a, b, na=1, nb=1):
        # a,b are half-width vectors. Each block can be tessellated into zones.
        centre, a, b = map(np.asarray, (centre, a, b))
        blocks.append((centre, a, b, na, nb, len(names)))
        for i in range(na):
            for j in range(nb):
                centres.append(centre + a*((2*i+1)/na-1) + b*((2*j+1)/nb-1))
                areas.append(4*np.linalg.norm(a)*np.linalg.norm(b)/(na*nb))
                names.append(kind)
    for sx in [-1, 1]:
        for sy in [-1, 1]:
            angle = 0. if jam and sx==-1 and sy==-1 else cant
            tx = np.array([sx, 0., 0])
            ty = np.array([0., sx*math.cos(angle), sx*sy*math.sin(angle)])
            tz = np.cross(tx, ty)
            root = np.array([sx*1.05, sy*3.875, 0.])
            add('PV', root+tx*12.5+tz*.0501, tx*12.5, ty*3.125, 5, 5)
            for station in range(5):
                for side in [-1,1]:
                    add('MPPT',root+tx*(2.5+station*5+side*1.005)+ty*(sx*sy*3.385)-tz*.02515, tx, ty*.25)
    for sy in [-1, 1]:
        add('rack', (0,sy*7.5,0), (0,sy*6.5,0), (0,0,3), 13,6)
        for y in [1.54,2.56]:
            for sz in [-1,1]:
                add('endpoint', (.05,sy*y,sz*3.55), (0,.5,0), (0,0,.5))
    for sz in [-1,1]:
        for k in range(4):
            angle=k*math.pi/2
            r=np.array([math.cos(angle),math.sin(angle),0.])
            add('pod', .72*r+np.array([0.,0.,sz*4.70]), r*.5,(0,0,.25))
    for sx in [-1,1]:
        for sy in [-1,1]:
            for j,y in enumerate((9.8,3.2)):
                a=math.radians(45*sy*(1 if j else -1))
                add('vane', (sx*29.5,sy*y,0), (1.5,0,0), (0,1.5*math.cos(a),1.5*math.sin(a)))
    return blocks, np.array(names), np.array(centres), np.array(areas)


@njit
def trace(centres, basis_u, basis_v, norms, halves, divisions, starts, points, zones):
    """Hit nearest rectangular surface per cosine-weighted ray, averaged over both faces."""
    result=np.zeros((zones,zones))
    for src in range(len(centres)):
        nu,nv=divisions[src]
        for i in range(nu):
            for j in range(nv):
                zone=starts[src]+i*nv+j
                for sample in points:
                    du=((i+sample[0])/nu*2-1)*halves[src,0]
                    dv=((j+sample[1])/nv*2-1)*halves[src,1]
                    p=centres[src]+du*basis_u[src]+dv*basis_v[src]
                    d=sample[2]*basis_u[src]+sample[3]*basis_v[src]+sample[4]*norms[src]
                    best,hit=1e20,-1
                    for target in range(len(centres)):
                        if target==src:
                            continue
                        nx,ny,nz=norms[target]
                        den=nx*d[0]+ny*d[1]+nz*d[2]
                        if abs(den)<1.e-10:
                            continue
                        x,y,z=centres[target,0]-p[0],centres[target,1]-p[1],centres[target,2]-p[2]
                        t=(nx*x+ny*y+nz*z)/den
                        if t<=1e-8 or t>=best:
                            continue
                        x,y,z=t*d[0]-x,t*d[1]-y,t*d[2]-z
                        a=(x*basis_u[target,0]+y*basis_u[target,1]+z*basis_u[target,2])/halves[target,0]
                        if abs(a)>=1:
                            continue
                        b=(x*basis_v[target,0]+y*basis_v[target,1]+z*basis_v[target,2])/halves[target,1]
                        if abs(b)>=1:
                            continue
                        tu,tv=divisions[target]
                        hit=starts[target]+int((a+1)*tu/2)*tv+int((b+1)*tv/2)
                        best=t
                    if hit>=0:
                        result[zone,hit]+=1
    return result/len(points)


class Enclosure:
    def __init__(self, cant, samples_power, solar, aged=False, jam=False,extra_blocked=0., use_vendor_face=True):
        blocks, self.names, self.centres, self.area = geometry(cant,jam)
        c,u,v,nu,nv,starts=map(np.array,zip(*blocks))
        halves=np.column_stack([np.linalg.norm(u,axis=1),np.linalg.norm(v,axis=1)])
        u=u/halves[:,:1]; v=v/halves[:,1:]
        # Five-dimensional scrambled Sobol: zone location, diffuse direction and face.
        s=qmc.Sobol(5,scramble=True,seed=412).random_base2(samples_power)
        p=np.column_stack([s[:,:2],np.sqrt(s[:,2])*np.cos(2*np.pi*s[:,3]),
                          np.sqrt(s[:,2])*np.sin(2*np.pi*s[:,3]),
                          np.sqrt(1-s[:,2])*np.where(s[:,4]<.5,-1.,1.)])
        raw=trace(c,u,v,np.cross(u,v),halves,np.column_stack([nu,nv]),starts,p,len(self.area))
        # Geometric reciprocity. Total samples per zone are equal, so weight the
        # two estimators by their projected Monte Carlo variance (~zone area).
        a=self.area[:,None]
        directed=a*raw
        conductance=(directed/a+directed.T/a.T)/(1/a+1/a.T)
        self.view=conductance/a
        f=self.view
        self.kind={k:np.flatnonzero(self.names==k) for k in set(self.names)}
        self.eps=np.ones(len(self.area))
        self.incident=np.zeros(len(self.area))
        self.absorbed=np.zeros(len(self.area))
        # ASSUMPTION: unmodelled ribs/packages block this fraction of the two
        # hemispheres. A same-temperature enclosure models their net exchange.
        # Vane optical side and rear use an effective mean thermal emissivity.
        grazing=math.sin(math.radians(2)+.00465047/.65)
        for typ,em,alpha,cos,blocked in [
            ('PV',.845,.86,math.cos(cant),.08),('rack',.86,.105,grazing,.11),
            ('MPPT',.86,.105,min(1,math.cos(max(0,cant-math.asin(grazing)))),.06),('endpoint',.86,.105,grazing,.06),
            ('pod',.78,.16,math.sin(math.radians(3.5)),.10),('vane',.41,.18,2**-.5,.02)]:
            idx=self.kind[typ]
            if use_vendor_face and typ in ('rack','MPPT','endpoint'):
                em,alpha=.88,.10
            if typ=='rack':
                # New transverse rails and all tile attachment hardware bound
                # 0.040 m² further obstruction across the two hemispheres.
                blocked+=.065/2
            if aged and typ in ('rack','MPPT','endpoint'):
                em,alpha=.78,.16
            if aged and typ in ('PV','rack','MPPT','endpoint'):
                blocked+=(1-blocked)*.15
            if typ in ('rack','MPPT','endpoint'):
                blocked+=extra_blocked
            f[idx,idx]+=blocked
            self.eps[idx]=em
            self.incident[idx]=self.area[idx]*solar*cos
            self.absorbed[idx]=alpha*self.incident[idx]
        # New supports add at most 400 mm² sun-normal area per tile; charge
        # all absorbed power to the tile at conservative bare-metal alpha 0.40.
        self.absorbed[self.kind['rack']]+=.0004*.40*solar
        if jam:
            # The first 25 cassette zones and 10 fins belong to the failed wing.
            for typ,n,alpha in [('PV',25,.86),('MPPT',10,.105)]:
                idx=self.kind[typ][:n]
                self.incident[idx]=self.area[idx]*solar
                self.absorbed[idx]=self.incident[idx]*alpha
        self.sky=1-f.sum(axis=1)
        if self.sky.min()<0: raise ValueError('negative sky view factor')
        self.lu=lu_factor(np.eye(len(f))-f)
        self.reciprocity_m2=float(np.max(np.abs(a*f-(a*f).T)))
        racks,pvs=self.kind['rack'],self.kind['PV']
        self.rack_to_pv=f[racks,:][:,pvs].sum(1)*2

    def solve(self, watts):
        heat=self.absorbed+watts
        # q/(2A) = radiosity - irradiation. J = eps*sigma*T⁴ + (1-eps)*G.
        q=heat/(2*self.area)
        j=lu_solve(self.lu,q)
        temp=((q/self.eps+j-q)/SIGMA)**.25
        escaped=2*self.area*j*self.sky
        return temp, float(escaped.sum()-heat.sum())
