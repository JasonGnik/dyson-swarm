"""Independent limits, conservation checks and observational regression."""
import sys
from pathlib import Path
from dataclasses import replace

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


@pytest.fixture(scope='module')
def natural():
    return m.wind(2000.)


def test_transonic_radial_parker_against_lambert_w():
    tube = m.Tube(expansion=1., sigma=0.)
    cs = 125e3
    rc = m.BIND/(2*cs**2)
    def exact(r):
        arg = -(rc/r)**4*np.exp(3-4*rc/r)
        return cs*np.sqrt(-lambertw(arg,np.where(r<rc,0,-1)).real)
    ub = exact(np.array(m.RB))
    yb = 300.
    # No wave pressure or turbulence. Overall density is arbitrary.
    state = (1.,yb,1.,cs**2,1.,ub*yb,ub,ub,0.,cs,rc,0.)
    r = np.array([m.RB,1.7,rc*.99,rc*1.01,8.,20.])
    _,u = m.inner_profile(r,state,tube)
    np.testing.assert_allclose(u,exact(r),rtol=2e-10)


def test_wkb_undamped_action():
    yb=300.
    y=np.geomspace(1,yb,32)
    d=m.waves(y,yb,3.,0.)
    np.testing.assert_allclose(d*(1+y)**2/y,3*(1+yb)**2/yb)
    np.testing.assert_array_equal(m.heating_fraction(yb,y,0.),0.)


def test_reflection_heating_integral():
    yb,yc,s=300.,5.,.16
    # Integrate Q A dr / Fprop_b after changing integration variable to y.
    numerical=quad(lambda y: s*m.waves(y,yb,1.,s)/(1+yb),yc,yb)[0]
    assert m.heating_fraction(yb,yc,s)==pytest.approx(numerical,rel=1e-12)


def test_pressure_term_is_gradient_of_wave_pressure():
    y,yb,d,s=6.,150.,.4,.17
    def pressure(rho):
        return .5*rho*m.waves(np.sqrt(rho),yb,d,s)
    rho=y*y
    step=rho*1e-5
    diff=(pressure(rho+step)-pressure(rho-step))/(2*step)
    assert diff==pytest.approx(m.pressure_derivative(y,yb,d,s),rel=2e-8)


def test_static_transition_region_conduction():
    rho,cs=1e-12,90e3
    temp=cs**2*m.MP/(2*m.KB)
    pressure=rho*cs**2
    # q^2/2 = integral kappa(T) n(T)^2 Lambda(T) dT at constant p.
    integral=m.KAPPA*m.CR*(pressure/(2*m.KB))**2*temp
    assert m.tr_flux(rho,cs,0.)==pytest.approx(np.sqrt(2*integral))


def test_flowing_transition_region_radiation_independent_integral(natural):
    w,_=natural
    temp,ub,rho=w['T_K'],w['ub'],w['rho']
    def emissivity_dz_dx(x):
        cond=m.tr_flux(rho/x,np.sqrt(2*m.KB*temp*x/m.MP),ub*x)
        return (rho/(m.MP*x))**2*m.CR/(temp*x)**.5 * m.KAPPA*(temp*x)**2.5*temp/cond
    assert quad(emissivity_dz_dx,0,1)[0]==pytest.approx(w['rad_tr'],rel=1e-8)


def test_two_critical_points_and_flux_continuity(natural):
    w,state=natural
    profile=m.radial_profile(w,state,m.Tube())
    r,area,rho,u,va,temp,dv=profile.T
    np.testing.assert_allclose(rho*u*area,w['j'],rtol=2e-10)
    np.testing.assert_allclose(va*np.sqrt(m.MU*rho)*area,m.Tube().field,rtol=2e-10)
    i=np.argmin(abs(r-w['rc_R']))
    assert u[i]==pytest.approx(w['uc'],rel=3e-6)
    k=np.argmin(abs(r-w['ra_R']))
    assert va[k]==pytest.approx(u[k],rel=1e-10)
    assert w['rc_R']<w['ra_R']


def test_momentum_equation_independent_radial_derivative(natural):
    w,state=natural
    t=m.Tube()
    for r in [1.025,1.6,2.4,5.0]:
        dr=1e-5
        y,u=m.inner_profile(np.array([r-dr,r,r+dr]),state,t)
        rho=w['rho']*(y/w['yb'])**2
        dv2=m.waves(y,w['yb'],w['dv2'],t.sigma)
        p=rho*(2*m.KB*w['T_K']/m.MP+dv2/2)
        # Steady momentum in coordinates measured in solar radii.
        lhs=rho[1]*u[1]*(u[2]-u[0])/(2*dr)
        rhs=-(p[2]-p[0])/(2*dr)-rho[1]*m.BIND/r**2
        assert abs(lhs-rhs)<2e-7*rho[1]*m.BIND/r**2


def test_terminal_energy_against_alfven_surface(natural):
    w,s=natural
    diag=m.diagnostics(w,s,m.Tube())
    assert abs(diag['energy_mismatch_at_ra'])<1e-8*w['flux']
    u,*_=m.outer_state(1e7,w,m.Tube())
    assert u==pytest.approx(w['vinf'],rel=2e-5)


def test_high_forcing_alfven_radius_is_first_root():
    w,state=m.wind(20000.)
    assert w['rc_R']<w['ra_R']<4
    y,u=m.inner_profile(np.array([w['ra_R']]),state,m.Tube())
    assert y[0]==pytest.approx(1.,rel=1e-8)


def test_quadrature_convergence(natural):
    w,_=natural
    finer,_=m.wind(2000.,replace(m.Tube(),quadrature=72))
    assert finer['rad_corona']==pytest.approx(w['rad_corona'],rel=1e-7)
    assert finer['j']==pytest.approx(w['j'],rel=1e-7)


def test_ulysses_reference(natural):
    w,s=natural
    measured=2.7e6*m.MP*(1+4*.044)*758e3
    assert w['j_1AU']==pytest.approx(measured,rel=.05)
    assert m.outer_state(m.AU/m.R,w,m.Tube())[0]==pytest.approx(758e3,rel=.05)


def test_matched_control_and_speed_only():
    off=dict(flux=20.,j=1.,momentum=8.,work=32.+m.BIND)
    assert m.difference(off,off)['push_per_W'] is None
    on=off | dict(flux=38.,momentum=10.,work=50.+m.BIND)
    change=m.difference(on,off)
    assert change['delta_j']==0
    assert change['push_per_W']==pytest.approx(2/18)
    assert change['eta_wave']==pytest.approx(1.)


def test_cone_projection_and_flux_budget():
    tube=m.Tube()
    area=m.illuminated_area(.2,5e14,tube,5.)
    projection,edge=m.polar_projection(area,tube)
    assert edge==pytest.approx(5.)
    assert projection==pytest.approx((1+np.cos(np.deg2rad(5)))/2)
    assert m.illuminated_area(.05,1e12,tube)*tube.field==pytest.approx(1e12)
    sphere=4*np.pi*(m.RB*m.R)**2
    assert m.polar_projection(sphere/tube.expansion,tube)[0]==pytest.approx(0.)


def test_launcher_match_and_field_scaling(natural):
    w,_=natural
    assert m.matching(1)==1
    assert m.matching(.1)==pytest.approx(m.matching(10))
    a=m.launcher(w,1e12,1000.,.01)
    b=m.launcher(w,2e12,1000.,.04)
    assert b['bare_tape_total_kg']==pytest.approx(4*a['bare_tape_total_kg'])
    assert a['delta_B_rms_T']**2*w['va']/m.MU==pytest.approx(10.)


def test_unphysical_extension_rejected():
    with pytest.raises(ValueError,match='critical-point'):
        m.wind(50000.)


def test_relay_budget_and_axial_sign():
    import json
    result=json.loads((m.ROOT/'out/results.json').read_text())
    service=json.loads((m.ROOT/'out/interface_snapshot.json').read_text())
    assert result['relay_RF_W']==service['installed_relay_field_capacity']['coronal_RF_W']
    assert result['relay_RF_W']==service['legacy_relay']['duty_weighted']['coronal_RF_W']
    assert result['current_DS10']['ports']['RF']['instantaneous_ceiling_W']==0
    assert result['current_DS10']['eta_del'] is None
    for row in result['relay']:
        assert row['north_accel_north_exhaust']==-row['north_accel_south_exhaust']
        assert row['axial_force_magnitude_N']==pytest.approx(row['push_axial_per_RF_W']*result['relay_RF_W'])
    assert result['relay'][0]['delta_mass_kg_s']==0
    assert result['relay'][-1]['cap_ratio']<3e-6
