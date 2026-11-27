"""Analytic limits and regressions for the E1 screen."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


@pytest.mark.parametrize("albedo", [0., .05, .5, .999999, 1.])
@pytest.mark.parametrize("tau", [0., 1e-9, .3, 50., 1e6])
def test_two_stream_conservation(albedo,tau):
    r,t,a = m.two_stream((1-albedo)*tau,albedo*tau)
    assert min(r,t,a) >= 0
    assert r+t+a == pytest.approx(1.,abs=1e-12)
    if albedo == 0:
        assert t == pytest.approx(np.exp(-tau))
    if albedo == 1:
        assert t == pytest.approx(2/(2+tau))
        assert a == 0


def test_reciprocal_layer_adding():
    r,t,a = m.two_stream(.3,.5)
    double = m.two_stream(.6,1.)
    assert double[0] == pytest.approx(r+t*t*r/(1-r*r))
    assert double[1] == pytest.approx(t*t/(1-r*r))


def test_parker_critical_slope_and_actual_euler_equations():
    cs = 1.1e5
    rc = m.GM/(2*cs**2)
    assert m.parker_mach(rc,cs) == 1
    dr = rc*1e-4
    slope = (m.parker_mach(rc+dr,cs)-m.parker_mach(rc-dr,cs))/(2*dr)
    assert slope == pytest.approx(1/rc,rel=1e-5)
    for radius in [rc*.8,rc*2,rc*4]:
        v = cs*m.parker_mach(radius,cs)
        # Work needed per kg per d ln r to maintain an isothermal Parker solution.
        dlogv = (2*cs**2-m.GM/radius)/(v*v-cs**2)
        heat = cs**2*(2+dlogv)
        dv,dt = m.euler_gradient(v,cs**2,2,-m.GM/radius,heat)
        assert dv == pytest.approx(dlogv)
        assert dt == pytest.approx(0.,abs=1e-12)


def test_eddington_sign_area_and_tiring():
    assert m.signed_acceleration(m.F_EDD,0) == pytest.approx(m.G)
    assert m.signed_acceleration(0,m.F_EDD) == pytest.approx(-m.G)
    assert m.signed_acceleration(m.F_EDD,m.F_EDD) == 0
    assert m.tiring(1e25)*m.BIND == pytest.approx(1e25)
    assert m.tiring(1e25,np.sqrt(2*m.BIND)) == pytest.approx(m.tiring(1e25)/2)
    assert m.radial_tired_work(1,0) == 1
    assert m.radial_tired_work(200,1) == pytest.approx(1)
    assert m.radial_tired_work(200,1.1) < 1
    assert m.radial_tired_work(2,1e-9) == pytest.approx(2)
    w = quad(lambda z: 1/(1+z*z),0,np.inf)[0]
    assert m.cool_screen(m.F_EDD,1e5)['outward_work_upper_J_kg'] == pytest.approx(m.G*1e5*w)


@pytest.mark.parametrize("mode", ["adiabatic","finite_isothermal"])
def test_nozzle_conservation_on_physical_branch(mode):
    b,_,v,t,u0,energy = m.nozzle(mode)
    den = u0/(v*b*b)
    tail = b>2 if mode=="finite_isothermal" else np.ones_like(b,bool)
    assert np.all(v[tail]**2 >= m.GAMMA*t[tail])
    assert np.allclose(v[tail]**2/2+2.5*t[tail],energy)
    assert np.ptp(t[tail]/den[tail]**(m.GAMMA-1)) < 1e-11
    if mode=="finite_isothermal":
        inside = ~tail
        assert np.allclose((v[inside]**2-1)/2-np.log(v[inside]),2*np.log(b[inside]))


def test_opacity_limits_and_critical_density():
    ne = 1e21
    assert m.ion_ff(1e6,ne*2,ne*2) == pytest.approx(4*m.ion_ff(1e6,ne,ne))
    assert m.ion_ff(1e6,ne,0) == 0
    assert m.critical_density(1e-6) == pytest.approx(1.115e27,rel=.001)
    assert m.critical_density(2e-6) == m.critical_density(1e-6)/4
    assert m.hminus(6000,0,ne,1000) == (0,0)
    q=m.atmosphere()
    assert q['deposition_10_90_column_kg_m2'][0] < q['column_kg_m2'] < q['deposition_10_90_column_kg_m2'][1]
    assert q['kappa_bf'] > q['kappa_hminus_ff'] > q['kappa_es']


def test_emissivity_normalization():
    T=1e6
    ne=1e21
    # Kirchhoff integration with x=h nu/kT and constant gaunt factor.
    def spectral_power(x):
        nu=x*m.k*T/m.h
        Bnu=2*m.h*nu**3/m.c**2/np.expm1(x)
        return 4*np.pi*m.ion_ff(T,ne,ne,m.c/nu)*Bnu*m.k*T/m.h
    analytic=8*np.pi*.03692*m.k/m.c**2*ne**2*np.sqrt(T)
    assert quad(spectral_power,1e-10,50)[0] == pytest.approx(analytic,rel=1e-8)


def test_mass_supply_optical_depth_and_shadow():
    result=m.stress(1.5e14,1e5,1e25)
    col,_=m.feed()
    assert result['inflow_m_s']*2*col/1e5 == pytest.approx(result['mass_flux_kg_m2_s'])
    assert result['tau_es'] > 1 and result['ne_over_critical'] < 1
    assert result['unscattered_fraction'] < 1e-10
    w1=quad(lambda x: (1+x)**-2,0,np.inf)[0]
    w2=quad(lambda x: (1+x)**-4,0,np.inf)[0]
    rho=result['base_rho_kg_m3']
    ne=rho*(1+m.X)/(2*m.m_p)
    assert result['tau_es'] == pytest.approx(m.ES*rho*1e5/.7*w1)
    assert result['tau_ff'] == pytest.approx(m.ion_ff(1e6,ne,rho/m.m_p)*1e5/.7*w2)


def test_bound_solution_and_energy_conserving_escape():
    f=1e25/(2*np.pi*1e10)
    no=m.solve(f,1e5,2,m.CENTRAL)
    assert no['mdot_kg_s']==0 and no['v_inf_m_s'] is None
    out=m.solve(f,1e5,2,m.HIGH)
    q=out['hot']
    assert q['residual_W_m2']/f == pytest.approx(0,abs=1e-10)
    assert sum(q[k] for k in ['reflected_fraction','wind_abs_fraction','cool_surface_fraction','layer_abs_fraction'])==pytest.approx(1.)
    # Reconstruct radiative escape independently from the computed transfers.
    rerad = (q['cool_surface_fraction']+q['wind_abs_fraction']-q['wind_useful_fraction']
             +(q['layer_cooling_W_m2']+q['plume_cooling_W_m2']
               +q['mass_flux_kg_m2_s']*q['inward_work_J_kg'])/f)
    assert out['reradiated_fraction']==pytest.approx(rerad)
    assert 0 < out['eta_bind'] < out['eta'] <= 1
    assert out['mdot_kg_s'] <= m.tiring(out['power_W'],out['v_inf_m_s'])
    fine=m.equilibrium(f,1e5,m.HIGH,n=512)
    assert fine['T_K']==pytest.approx(q['T_K'],rel=.005)
    assert fine['bernoulli_J_kg']==pytest.approx(q['bernoulli_J_kg'],rel=.005)
    for check in m.tail_audit(out):
        assert check['integrated'] and check['stopped_at_100kK']
        assert abs(check['fractional_energy_error'])<1e-6
        assert 0 < check['ballistic_v_inf_m_s'] < check['adiabatic_v_inf_m_s']


def test_zero_incident_energy_and_photospheric_disk_power():
    assert m.tiring(0)==0
    assert m.cool_screen(0,1e5)['outward_work_upper_J_kg']==0
    assert m.equilibrium(0,1e5,m.HIGH) is None
