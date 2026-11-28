# Run from this folder: python3 run2.py  (needs numpy). t.csv = SIMBAD TAP basic table, queried 2026-11-28.
exec(open('opt.py').read())
import sys
accs=[1.18e-10,3.1e-10,1e-9]
out=[]
for k,r in rows.items():
    x,v,ly=state(r)
    Ts=[solve(-x,-v,a) for a in accs]
    out.append((Ts,names.get(k,k),r['sp_type'],ly,np.linalg.norm(v)/1e3))
out.sort(key=lambda o:o[0][0] or 1e99)
for Ts,n,sp,ly,vr in out:
    print(f"{n:14s} {sp:10s} {ly:5.1f} ly {vr:6.1f} km/s "+" ".join(f"{(t/YR/1e6 if t else float('nan')):6.2f}" for t in Ts))
