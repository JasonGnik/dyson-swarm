import csv, math
import numpy as np
PC=3.0857e16; YR=3.15576e7; KMS=1e3; LY=9.4607e15
rows={r['main_id'].strip():r for r in csv.DictReader(open('t.csv'))}
rows['* alf Cen A']['rvz_radvel']='-22.3'   # system barycentre RV from SIMBAD '* alf Cen'
def state(r):
    ra,de=math.radians(float(r['ra'])),math.radians(float(r['dec']))
    p=float(r['plx_value']); d=1000/p
    u=np.array([math.cos(de)*math.cos(ra),math.cos(de)*math.sin(ra),math.sin(de)])
    e_ra=np.array([-math.sin(ra),math.cos(ra),0]); e_de=np.array([-math.sin(de)*math.cos(ra),-math.sin(de)*math.sin(ra),math.cos(de)])
    k=4.74047*d/1000
    v=float(r['rvz_radvel'])*u + k*float(r['pmra'])*e_ra + k*float(r['pmdec'])*e_de
    return d*PC*u, v*KMS, d*3.26156
def tmin(r0,v0,a):
    # min-L2 control a(t)=c1+c2*t steering relative state (r0,v0)->0; feasible if max|a|<=a. Upper bound on true min time.
    def ok(T):
        # rel pos x'' = -u ; need x(T)=0,v(T)=0 with x=r0 target-relative... solve linear system
        A=np.array([[T,T*T/2],[T*T/2,T**3/6]])
        b=np.array([ -v0, -(r0+v0*T)])  # integral u dt = -v0 ; integral (T-t) u dt = -(r0+v0 T)
        # integral (T-t)(c1+c2 t) dt = c1 T^2/2 + c2 T^3/6
        M=np.array([[T,T*T/2],[T*T/2,T**3/6]])
        c=np.linalg.solve(M, b.reshape(2,3) if False else np.vstack([b[0],b[1]]))
        c1,c2=c[0],c[1]
        return max(np.linalg.norm(c1),np.linalg.norm(c1+c2*T))<=a
    lo,hi=1e9,1e18
    for _ in range(200):
        mid=math.sqrt(lo*hi)
        if ok(mid): hi=mid
        else: lo=mid
    return hi
names={'* alf Cen A':'Alpha Cen A/B','NAME Proxima Centauri':'Proxima Cen','NAME Barnard\'s star':'Barnard\'s','* tau Cet':'Tau Ceti','* eps Eri':'Eps Eridani','* ksi Boo A':'Xi Bootis A/B','* chi01 Ori':'Chi1 Orionis','HD 168442':'Gliese 710','* omi02 Eri':'40 Eri A','* alf CMa':'Sirius','*  61 Cyg A':'61 Cyg A','* eps Ind':'Eps Indi','Wolf  359':'Wolf 359','Ross  128':'Ross 128','*  70 Oph':'70 Oph','*  36 Oph A':'36 Oph A','* e Eri':'82 Eri','* del Pav':'Delta Pav','HD 219134':'HD 219134','* sig Dra':'Sigma Dra','* eta Cas':'Eta Cas','* alf PsA':'Fomalhaut','* alf Aql':'Altair'}
accs=[('v2',1.18e-10),('fullL',3.1e-10),('fus1e-9',1e-9)]
res=[]
for k,r in rows.items():
    x,v,ly=state(r)
    # target relative to Sun: we must reach x with velocity v
    r0=-x; v0=-v   # our state relative to target
    vrel=np.linalg.norm(v)/1e3
    T=[tmin(r0,v0,a)/YR/1e6 for _,a in accs]
    res.append((T[0],names.get(k,k),r['sp_type'],ly,vrel,*T))
res.sort()
print('name sp ly vrel_kms T_v2 T_fullL T_1e-9 (Myr) dv_v2(km/s)')
for t in res: print(f"{t[1]:14s} {t[2]:10s} {t[3]:5.1f} {t[4]:6.1f} {t[5]:6.2f} {t[6]:6.2f} {t[7]:6.2f}  dv~{1.18e-10*t[5]*1e6*YR/1e3:5.1f}")
