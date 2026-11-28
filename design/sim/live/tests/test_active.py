"""The acceptance gates compare live worker results with the independent Run D export."""
import json
import math
from pathlib import Path
import subprocess
import numpy as np
import pytest

HERE=Path(__file__).resolve().parent
EX=HERE.parents[2]/'engine/caplan/exports'
YEAR=31557600
PROFILE=json.loads((EX/'sim_params.json').read_text())['profiles']['active']

@pytest.fixture(scope='module')
def live():
    return json.loads(subprocess.check_output(['node',str(HERE/'active-probe.mjs')],text=True))

def test_signed_dispatch_and_momentum(live):
    for result,event in zip(live['checkpoints'],PROFILE['events'],strict=True):
        for field,key in [('force','signed_force_N'),('netSun','solar_common_net_force_N'),
                          ('flow','primary_export_kg_s'),('speed','primary_infinity_m_s'),('massFraction','mass_ratio')]:
            assert result[field]==pytest.approx(event[key],rel=1e-11,abs=1e-15)
        cosine=math.cos(math.radians(PROFILE['visuals']['plume_envelope_half_angle_deg']))
        assert result['force']==pytest.approx(result['sign']*result['flow']*result['speed']*cosine,rel=2e-12)
    track=live['directTrack']
    g=PROFILE['planetary_control']['planet_system_GM_m3_s2']
    solarGM=json.loads((HERE.parents[3]/'web/sim/data/parameters.json').read_text())['values']['GM_sun_m3_s2']
    masses=np.array([track['sunMass']]+[v/solarGM*PROFILE['mission']['initial_sun_kg']*
        (1 if i<4 else track['massFraction']) for i,v in enumerate(g)])
    applied=np.array(live['forces'],dtype=float)
    common=masses[:,None]*track['a']*np.array(track['axis'])
    trim=applied-common
    limits=np.array(PROFILE['planetary_control']['trim_rating_m_s2'])
    assert np.all(np.linalg.norm(trim,axis=1)/masses<=limits*1.0001)
    assert np.all(np.linalg.norm(applied[1:],axis=1)>0)
    # Common material recoil + giant jets; the rocky optical impulse is internal.
    giants=common[5:].sum(axis=0)
    material=track['force']*np.array(track['axis'])
    np.testing.assert_allclose(applied.sum(axis=0),material+giants+trim.sum(axis=0),rtol=1e-9)

def test_ladder_trip_clocks(live):
    end=live['arrived']
    assert end['t']/YEAR/1e6==pytest.approx(1.190,rel=.01)
    assert end['meters']==pytest.approx(4.37*299792458*YEAR,rel=1e-12)
    assert abs(end['v'])<1e-8 and end['flow']==0
    assert end['sunMass']==pytest.approx(PROFILE['mission']['end_sun_kg'])
    assert 46.6<live['mirrorMyr']<47.2 and 38<live['meanRatio']<41

def test_controlled_orbits_and_irradiance(live):
    assert live['allBound'] and live['maxDe']<.007 and live['hybridDe']<.007
    assert .99<=live['climate'][0]<=live['climate'][1]<=1.01
    assert 27500<live['resumeM']<32000
    print('Controlled',live['maxDe'],'hybrid',live['hybridDe'],'irradiance',live['climate'],'resume m',live['resumeM'])

def test_passive_control_comparison(live):
    assert live['passiveDe']>.007 and 0<live['passiveWindow']<=24000
    assert live['passiveClimate'][1]>1.01
    print('Passive',live['passiveDe'],'first sampled violation, yr',live['passiveWindow'])

def test_feedback_against_run_d_si_evaluator(live,monkeypatch):
    """Independent pair sum, then the original Run D SI actuator evaluator."""
    monkeypatch.syspath_prepend(str(EX.parent/'analysis'))
    from active_profile import command_SI
    sample=live['comparison']
    p=json.loads((HERE.parents[3]/'web/sim/data/parameters.json').read_text())['values']
    time=sample['t']
    g=p['G_m3_kg_s2']
    law=PROFILE['planetary_control']
    # The playback contract tabulates frequencies at the rounded engineering
    # radii. The original ten-body experiment derives them from J2000 elements.
    import active_planets
    exported=np.array(law['omega_rad_s_for_eight_systems'])*YEAR
    monkeypatch.setattr(active_planets,'OMEGA',np.r_[exported,active_planets.OMEGA[-1]])
    mu0=np.array([p['GM_sun_m3_s2']-g*law['natural_solar_loss_kg_s']*time,*law['planet_system_GM_m3_s2']])
    events=PROFILE['events']
    knots=[row['t_s'] for row in events]
    levels=[row['signed_acceleration_m_s2'] for row in events]
    a=np.interp(time,knots,levels)
    ts=np.array([k for k in knots if k<time]+[time])
    x=math.exp(-np.trapezoid(abs(np.interp(ts,knots,levels)),ts)/law['projected_flow_speed_m_s'])
    mu=mu0.copy()
    mu[[0,5,6,7,8]]*=x
    def field(state,gm):
        out=np.zeros((9,3))
        for i in range(9):
            for j in range(i):
                r=state[j,:3]-state[i,:3]
                inv=r/np.linalg.norm(r)**3
                out[i]+=gm[j]*inv
                out[j]-=gm[i]*inv
        for i in range(1,9):
            r,v=np.hsplit(state[i]-state[0],2)
            d=np.linalg.norm(r)
            pn=gm[0]/(p['c_m_s']**2*d**3)*((4*gm[0]/d-v@v)*r+4*(r@v)*v)
            out[i]+=pn
            out[0]-=pn*gm[i]/gm[0]
        return out

    ref,actual=np.array(sample['ref']),np.array(sample['actual'])
    expected_gravity=field(actual,mu)
    expected=command_SI(time,ref,actual,field(ref,mu0),expected_gravity)
    np.testing.assert_allclose(np.reshape(sample['commands'],(9,3)),expected,atol=8e-17,rtol=1e-7)
    expected_total=expected_gravity+expected-a*np.array(PROFILE['first_leg_sun_direction'])
    np.testing.assert_allclose(np.reshape(sample['total'],(9,3)),expected_total,atol=1e-15,rtol=1e-12)
