import numpy as np, math
exec(open('rdv.py').read().split("accs=")[0])
def plane(r0,v0):
    e1=r0/np.linalg.norm(r0); w=v0-np.dot(v0,e1)*e1
    e2=w/np.linalg.norm(w) if np.linalg.norm(w)>0 else np.cross(e1,[0,0,1])
    return np.array([np.dot(r0,e1),np.dot(r0,e2)]),np.array([np.dot(v0,e1),np.dot(v0,e2)])
N=600
def final(params,r0,v0,a):
    al,b1,b2,lnT=params; T=math.exp(lnT)
    t=(np.arange(N)+0.5)/N*T; dt=T/N
    A=np.array([math.cos(al),math.sin(al)]); B=np.array([b1,b2])/T
    p=A[None,:]+t[:,None]*B[None,:]
    u=a*p/np.linalg.norm(p,axis=1)[:,None]
    v=v0+u.sum(0)*dt
    x=r0+v0*T+((T-t)[:,None]*u).sum(0)*dt
    return np.concatenate([x/(a*T*T),v/(a*T)])
def solve(r0,v0,a):
    r0,v0=plane(r0,v0)
    best=None
    T0=np.linalg.norm(v0)/a+2*math.sqrt(np.linalg.norm(r0)/a)
    rng=np.random.default_rng(0)
    for s in range(60):
        P=np.array([rng.uniform(-math.pi,math.pi),rng.normal(0,3),rng.normal(0,3),math.log(T0*rng.uniform(0.3,1.5))])
        lam=1e-2
        for it in range(200):
            F=final(P,r0,v0,a); f=F@F
            if f<1e-18: break
            J=np.zeros((4,4))
            for j in range(4):
                d=np.zeros(4); d[j]=1e-6; J[:,j]=(final(P+d,r0,v0,a)-F)/1e-6
            step=np.linalg.solve(J.T@J+lam*np.eye(4),-J.T@F)
            Pn=P+step; Fn=final(Pn,r0,v0,a)
            if Fn@Fn<f: P=Pn; lam*=0.3
            else: lam*=10
        if F@F<1e-10:
            T=math.exp(P[3])
            if best is None or T<best: best=T
    return best
