from pathlib import Path
import sys

import numpy as np
import pytest
from scipy.integrate import solve_ivp
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


def test_hydrogen_latent_heat_and_derivatives():
    for t in (4500., 8000., 1e5, 1e7):
        rho = 1e-8
        theta, ei, x, cv, erho = m.eos(rho,t)
        assert ei == pytest.approx(1.5*theta+x*m.CHI)
        assert (m.eos(rho,t*1.00001)[1]-m.eos(rho,t/1.00001)[1])/(.00002*t) == pytest.approx(cv,rel=2e-5)
        deriv = (m.eos(rho*1.00001,t)[1]-m.eos(rho/1.00001,t)[1])/.00002
        assert deriv == pytest.approx(erho,rel=3e-4,abs=3.)
    assert m.eos(1e-8,4000.)[2] < .001
    assert m.eos(1e-8,1e5)[2] > .999


def test_flux_tube_endpoints():
    for expansion in (1.,4.):
        dx,af,vol,pot,pc,base,Tb=m.grid(64,expansion)[0]
        assert sum(dx)==pytest.approx(9*m.R)
        assert af[0]==1 and af[-1]==pytest.approx(100*expansion)
        assert 1e-7 < base < 1e-6 and 4500<Tb<5500


def test_hydrostatic_drift():
    res,z,z0,g,_,_=m.run(n=48,flux=0.,mode=1,end=1e5,sample=True)
    assert res["stop"]=="end"
    assert np.max(abs(np.expm1(z[::3]-z0[::3])))<.01
    assert np.max(abs(z[1::3]*1e5)/np.sqrt(m.KBM*np.exp(z[2::3])))<.01


def test_parker_transonic_solution():
    res,z,z0,g,_,_=m.run(n=96,flux=0.,mode=2,end=80000.,sample=True)
    assert res["stop"]=="end"
    rel=abs(np.expm1(z[2::3]-z0[2::3]))
    assert rel.max()<.003
    weighting=np.maximum(.1,abs(z0[1::3]))
    assert np.sqrt(np.mean(((z[1::3]-z0[1::3])/weighting)**2))<.08
    assert z[1]<np.sqrt(2*m.KBM*1.8e6)/1e5<z[-2]


def test_conduction_fourier_decay():
    # Linear, unsaturated limit of the production face flux, periodic box.
    n,T0,ne,L = 48,1e6,1e17,1e6
    heat_capacity=3*m.k*ne
    dx=L/n
    initial=T0+10*np.cos(2*np.pi*(np.arange(n)+.5)/n)
    dt=heat_capacity/(1e-11*T0**2.5*(2*np.pi/L)**2)
    def rhs(t,T):
        q=np.array([m.heatflux(T[i-1],T[i],ne,ne,dx) for i in range(n)])
        return (q-np.roll(q,-1))/(dx*heat_capacity)
    got=solve_ivp(rhs,[0,dt],initial,method="BDF",rtol=1e-11,atol=1e-9)
    assert np.max(abs((got.y[:,-1]-T0)-(initial-T0)/np.e))<.015
    cap=ne*m.k*T0*np.sqrt(m.k*T0/m.m_e)
    assert 0 < -m.heatflux(T0,10*T0,ne,ne,.001) <= cap


def test_uniform_slab_and_cutoff():
    T=np.full(16,1e6)
    nu=1e9
    ne=m.NCRIT*nu**2*.1
    rho=np.full(16,ne*m.m_p)
    dx=np.full(16,2e5)
    out=m.ray(rho,T,np.ones(16),dx,nu,1.)
    alpha=.3692*ne**2*(-np.expm1(-m.h*nu/(m.k*T[0])))/(T[0]**.5*nu**3)/np.sqrt(.9)
    assert out[3]==pytest.approx(np.exp(-alpha*sum(dx)))
    assert sum(out[0])+sum(out[2:5])==pytest.approx(1.)
    out=m.ray(rho*11,T,np.ones(16),dx,nu,1.)
    assert out[2]==1 and out[3]==0 and sum(out[0])==0
    assert sum(out[1])==pytest.approx(-2/m.c)
    rho[:8]*=50
    out=m.ray(rho,T,np.ones(16),dx,nu,1.)
    assert out[3]==0 and out[2]>0
    assert sum(out[0])+out[2]==pytest.approx(1.)
    assert sum(out[1])*m.c==pytest.approx(-1-out[2])


def test_laser_absorption_and_scattering():
    T=np.full(10,5000.)
    rho=np.full(10,1e-6)
    x=np.full(10,.01)
    dx=np.full(10,1e4)
    heat,force,ref,trans,scatter,_=m.ray(rho,T,x,dx,m.LASER,1.)
    n = rho[0]/m.m_p
    ff=m._laser.ion_ff(T[0],n*.01,n*.01,1.064e-6)
    op=sum(m._laser.hminus(T[0],n*.99,n*.01,1064.))+ff
    assert trans==pytest.approx(np.exp(-(op+n*.01*m.SIGMA_T)*sum(dx)),rel=1e-5)
    assert heat.sum()+scatter+trans==pytest.approx(1.)
    assert ref==0 and force.sum()<0


def test_beam_energy_conservation():
    a=m.run(n=48,flux=1e5,end=1000.)
    assert a["stop"]=="end" and a["ledger_error"]<.01
    l=a["ledger_mean"]
    assert sum(l[k] for k in ("absorbed","transmitted","reflected","scattered"))==pytest.approx(1e5,rel=1e-6)


def test_eos_inversion_partial_ionization_grid():
    t,rho=np.meshgrid(np.geomspace(200.,1e8,250),np.geomspace(1e-20,1e-5,60))
    t,rho=t.flatten(),rho.flatten()
    e=m.eos(rho,t)[1]
    w=np.column_stack((np.ones_like(t),np.zeros_like(t),e/1e10)).flatten()
    assert np.max(abs(np.exp(m.unpack(w,rho)[2::3])/t-1))<1e-8


def test_stationary_residual_matches_face_transport():
    import settle
    g,z=m.grid(48,1.)
    mass_scale=1e-7
    dz=settle.residual(z,g,.914e9,1e5,mass_scale)
    _,ld,md,_=m.terms(z,g,.914e9,1e5,0)
    np.testing.assert_allclose(dz[::3],-np.diff(md)/mass_scale,atol=1e-12)
    assert sum(dz[2::3])*max(1000.,mass_scale*m.BIND)==pytest.approx(ld[0]+ld[8]+ld[9]-ld[4]-ld[5]+ld[6]-ld[7])


def test_focused_mesh_and_hot_side_transport():
    g,z = m.grid(96,1.,focus=(194450.,20.))
    assert np.min(g[0])>0 and np.min(g[0])<=20.
    assert sum(g[0])==pytest.approx(9*m.R)
    assert z.size==3*len(g[0])
    expected=-1e-11*1e6**2.5 * 1./1e7
    for hot_side in (False,True):
        assert m.heatflux(1e6-.5,1e6+.5,1e18,1e18,1e7,hot_side)==pytest.approx(expected,rel=1e-6)
    cap=1e17*m.k*1e6*np.sqrt(m.k*1e6/m.m_e)
    assert -m.heatflux(5000.,1e6,1e14,1e17,1e-5,True)==pytest.approx(cap,rel=1e-6)


def test_dark_allowance_and_transient_credit():
    import summarize
    import json
    case=json.loads((m.ROOT/'out/step/n96_a1_f3_p3e+07.json').read_text())
    valid=summarize.metrics(case)
    assert valid['steady'] and 0 < valid['eta_del_lower'] < valid['eta_gross_ballistic_snapshot']
    assert valid['push_lower_N_W']==pytest.approx(valid['induced_mass_lower_kg_m2_s']*valid['ballistic_vinf_m_s']/valid['actual_W_m2'])
    case['mass_spread']=.5
    assert summarize.metrics(case)['eta_del_lower'] is None
