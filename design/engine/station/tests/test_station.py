from dataclasses import replace
from math import pi, sqrt
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import model as m


@pytest.mark.parametrize('v',[1.,4e5,.95*m.C])
def test_relativistic_kinetic_inverse(v):
    q=7.
    f=q*m.proper(v)
    assert m.momentum(q,m.kinetic(q,f))==pytest.approx(f)
    assert m.velocity(f/q)==pytest.approx(v)
    if v==1:
        assert m.kinetic(q,f)==pytest.approx(q*v**2/2)


def test_caplan_limit_without_inflow_or_weight():
    q=1e12
    primary=.25*q*m.proper(.004*m.C)
    assert m.velocity(primary/(.75*q))/1e3==pytest.approx(399.73,rel=.001)
    assert .75*q*m.proper(.0001*m.C)/primary==pytest.approx(.075,rel=.0001)
    assert m.kinetic(.75*q,primary)==pytest.approx(5.99e22,rel=.002)


def test_escape_threshold():
    q=9.
    at=m.momentum(q,q*m.GM/m.R)
    assert m.escaping(q,at*.99)==0
    assert m.escaping(q,at*2)==pytest.approx(sqrt(3)*at,rel=1e-6)


def test_intake_pressure_and_geometry():
    d=m.Design()
    r=m.intake(1e12,d)
    assert r['field_T']**2/(2*m.MU)==pytest.approx(r['ram_Pa'])
    assert r['density_kg_m3']*r['area_m2']*d.arrival_m_s==pytest.approx(1e12)
    partial=m.intake(1e12,replace(d,captured_fraction=.25))
    assert partial['radius_m']==pytest.approx(.5*r['radius_m'])
    assert partial['ram_Pa']==pytest.approx(r['ram_Pa'])
    assert r['ampere_turn_per_loop']*m.MU/(4*d.cell_radius_m)==pytest.approx(r['field_T'])


def test_separation_count_and_bypass():
    unit=m.separator(0,True)['unit_kg_s']
    assert m.separator(2.5*unit,True)['units']==3
    assert m.separator(1e14,False)['dc_W']==0


def test_helium_density_squared_and_pressure():
    r=m.helium_screen(1e20)
    double=m.helium_screen(1e20,field=40)
    assert double['density_kg_m3']==pytest.approx(4*r['density_kg_m3'])
    assert double['hot_inventory_kg']==pytest.approx(r['hot_inventory_kg']/16)
    assert r['hot_inventory_kg']*r['specific_power_W_kg']==pytest.approx(1e20)


def test_coolant_and_dark_sky_limits():
    mass,pump=m.loop(100,10,1000)
    assert mass==pytest.approx(40/3000)
    assert pump==pytest.approx(1e5/(600*1000))
    d=replace(m.Design(),solar_projection=0)
    assert m.radiator_flux(600,d)/m.radiator_flux(300,d)==pytest.approx(16)
    with pytest.raises(ValueError):
        m.radiator_flux(100, m.Design())


@pytest.mark.parametrize('mode',m.OPTIONS)
def test_balances_at_reference(mode):
    d=m.Design()
    r=m.evaluate(1e12,1e25,mode)
    b=r['nominal']
    assert r['primary_kg_s']+r['return_kg_s']+r['fusion_W']/m.C**2==pytest.approx(1e12)
    assert r['intake']['incoming_N']+r['return_reference_N']==pytest.approx(r['primary_local_N'])
    input_w=b['beam_W']+r['fusion_W']+r['intake']['incoming_heat_W']+r['intake']['cold_leak_W']+b['solar_heat_W']
    output_w=r['primary_kinetic_W']+r['return_kinetic_W']+b['warm_W']+b['hot_W']
    assert output_w==pytest.approx(input_w,rel=1e-12)
    assert m.BW*b['warm_W']+m.BH*b['hot_W']==pytest.approx(b['pump_W'])
    assert r['peak']['beam_W']<=1.000001e25
    assert r['mass_loaded_force_deficit_N']>0
    assert r['sized_mass_kg']==pytest.approx(sum(r['mass_kg'].values()))
    assert r['return_upper_at_peak_N']==pytest.approx(m.momentum(r['return_kg_s'],1.2*r['return_kinetic_W']))
    assert r['fault']['radial_efold_days']==pytest.approx(10.4,abs=.01)
    assert r['helium_burn_kg_s']<=d.helium_fraction*1e12


def test_electric_optimum_equal_speeds_with_no_reserve():
    r=m.evaluate(1e12,1e25,d=replace(m.Design(),return_margin=0))
    assert r['primary_m_s']==pytest.approx(r['return_m_s'])
    assert r['acceleration_north_m_s2']<0


def test_zero_and_insufficient_or_excess_inflow():
    for mode in m.OPTIONS:
        assert 'peak' not in m.evaluate(1e9,0,mode)
    assert 'exceeds' in m.evaluate(1e12,1e25,'fusion',replace(m.Design(),arrival_m_s=405506.))['status']


def test_loaded_hover_and_dispatch():
    candidates=m.balanced_electric_commands(1e12)
    r=m.dispatch(candidates,1e25)
    assert m.dispatch(candidates,1.) is None
    assert abs(r['axial_residual_N']) < 1e-12*r['primary_local_N']
    assert r['mass_loaded_return_required_N']==pytest.approx(r['return_reference_N'])
    assert r['escaping_N'] < r['primary_local_N'] < r['max_local_primary_any_split_N']
    assert r['peak']['beam_W'] < 1e21
    assert r['fault']['return_trim_N'] > 0
    assert r['cap_hole_radius_m'] < .688*m.AU*.08


def test_projected_receiver_power_and_radiator_sizing():
    r=m.evaluate(1e12,1e25)
    d=m.Design()
    assert r['receiver_equivalent_radius_m']**2*pi*d.incident_flux_W_m2==pytest.approx(1e25)
    assert r['warm_radiator_area_m2']*m.radiator_flux(d.warm_K,d)==pytest.approx(r['peak']['warm_W'])
    assert r['hot_radiator_area_m2']*m.radiator_flux(d.hot_K,d)==pytest.approx(r['peak']['hot_W'])


def test_reionization_increments_power_and_heat():
    d=m.Design()
    base=m.intake(1000.,d)
    full=m.intake(1000.,replace(d,reionized_fraction=1))
    specific=full['ionization_dc_W']/1000.
    assert specific==pytest.approx(1.45e9,rel=.01)
    assert full['dc_W']-base['dc_W']==pytest.approx(1000*specific)
    assert full['mass_kg']>base['mass_kg']


def test_optimistic_net_return_bound_is_tangent():
    d=m.Design()
    k=m.G*d.mpd_kg_W/d.mpd_eff
    q=1e12
    f=q*m.proper(1/k)
    opt=q/(k*(1+sqrt(1-1/(k*m.C)**2)))
    assert f-k*m.kinetic(q,f)==pytest.approx(opt)
    assert .5*f-k*m.kinetic(q,.5*f)<opt


def test_restart_impulse_and_margin():
    r=m.dispatch(m.balanced_electric_commands(1e12),1e25)
    fault=r['fault']
    assert fault['min_trim_time_after_1h_s']*fault['trim_m_s2']==pytest.approx(m.G*3600)
    assert fault['trim_m_s2'] < m.G*3600/600
    assert fault['return_trim_N']/r['return_reference_N']==pytest.approx(sqrt(1.2)-1,rel=1e-8)
