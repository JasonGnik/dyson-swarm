"""Physics gates. The IAS15 references do not import the browser force routine."""
import importlib.util
import json
import math
from pathlib import Path
import subprocess

import numpy as np
import pytest
from scipy.integrate import solve_ivp

LIVE = Path(__file__).resolve().parents[1]
ROOT = LIVE.parents[2]
E = ROOT / "design/engine/exhibit/exports"
DAY = 86400
YEAR = 365.25*DAY


def read(path):
    return json.loads(path.read_text())


@pytest.fixture(scope="module")
def result():
    return json.loads(subprocess.check_output(["node", str(LIVE/"tests/probe.mjs")], text=True))


@pytest.fixture(scope="module")
def p():
    return read(ROOT/"web/sim/data/parameters.json")["values"]


def reference(initial, gm, light_gm, north_accel, elapsed, solar_g):
    # All positions in metres and velocities in m/s. A radial photon term and
    # translating-frame acceleration are independent from gravitational mass.
    def external(x):
        rad = np.linalg.norm(x)
        return light_gm*x/rad**3 - np.array([0., north_accel, 0.])

    try:
        import rebound
    except ImportError:
        def rhs(t, s):
            x=s[:3]
            return [*s[3:], *(-gm*x/np.linalg.norm(x)**3+external(x))]
        sol=solve_ivp(rhs,(0,elapsed),initial,method="DOP853",rtol=2e-13,atol=1e-10)
        assert sol.success
        return sol.y[:,-1]
    sim=rebound.Simulation()
    sim.G=solar_g
    sim.add(m=gm/solar_g)
    sim.add(x=initial[0], y=initial[1], z=initial[2], vx=initial[3], vy=initial[4], vz=initial[5])
    sim.integrator="ias15"
    if light_gm and not north_accel and importlib.util.find_spec("reboundx"):
        import reboundx
        extras=reboundx.Extras(sim)
        radiation=extras.load_force("radiation_forces")
        # beta is explicit. Take the negligible-v/c limit to match the
        # browser pressure-only model with Poynting–Robertson drag omitted.
        radiation.params["c"]=1e30
        extras.add_force(radiation)
        sim.particles[0].params["radiation_source"]=1
        sim.particles[1].params["beta"]=light_gm/gm
    elif light_gm or north_accel:
        def force(pointer):
            body=pointer.contents.particles[1]
            ax,ay,az=external(np.array(body.xyz))
            body.ax+=ax
            body.ay+=ay
            body.az+=az
        sim.additional_forces=force
    sim.integrate(elapsed)
    return np.array([*sim.particles[1].xyz,*sim.particles[1].vxyz])


def test_manifest_reproduction_and_sources():
    spec=importlib.util.spec_from_file_location("live_generate",LIVE/"generate.py")
    generator=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    record=read(generator.OUTPUT)
    assert generator.generate()==record
    assert record["values"].keys()==record["provenance"].keys()
    for source in record["provenance"].values():
        assert (ROOT/source["file"]).is_file() and source["key"]
    assert len(record["values"]["rings"])==64


def test_kepler_conservation_and_refinement(p,result):
    coarse,fine=result["orbit4"],result["orbit8"]
    truth=reference(coarse["initial"],p["GM_sun_m3_s2"],0,0,coarse["elapsed"],p["G_m3_kg_s2"])
    errors=[np.linalg.norm(truth[:3]-np.array(row["s"][:3]))/p["AU_m"] for row in (coarse,fine)]
    print(f"Kepler: peak |ΔE/E| {coarse['de']:.3g}, |Δh/h| {coarse['dh']:.3g}, 4-year position errors {errors} AU")
    assert coarse["de"]<7e-6 and coarse["dh"]<2e-12
    assert errors[0]<0.0004 and 3.9<errors[0]/errors[1]<4.1


@pytest.mark.parametrize("age",["fresh","aged"])
def test_hover_and_thrust(p,result,age):
    r=result[age]
    assert r["n"]==r["operating"] and r["drift"]<4
    ledger=read(E/"mission_trace.json")["series"][age+"_push"]
    assert r["force"]==pytest.approx(ledger["force_N"],rel=.01)
    assert r["a"]==pytest.approx(ledger["acceleration_m_s2"],rel=.01)
    assert r["distance"]==pytest.approx(.5*r["a"]*r["seconds"]**2,rel=1e-8)
    assert r["velocity"]==pytest.approx(r["a"]*r["seconds"],rel=1e-8)
    print(f"{age}: thrust {r['force']:.8e} N, a {r['a']:.8e} m/s², max 60-day radial error {r['drift']:.3f} m")


@pytest.mark.parametrize("age",["fresh","aged"])
def test_secular(p,result,age):
    r=result[age]
    t=r["travelEnd"]["end"]/YEAR/1e6
    assert r["travelEnd"]["x"]==pytest.approx(p["target_ly"],abs=1e-10)
    assert r["travelEnd"]["v"]==0
    assert r["mid"]["x"]==pytest.approx(p["target_ly"]/2,abs=1e-10)
    assert r["mid"]["v"]>0 and r["travelEnd"]["a"]<0
    assert t==pytest.approx(46.61 if age=="fresh" else 47.21,abs=.006)
    assert r["push"]["x"]==pytest.approx(1.187006 if age=="fresh" else 1.1572,rel=.001)
    print(f"{age}: 10 Myr {r['push']['x']:.6f} ly; braked {t:.6f} Myr")


def test_fall_against_reference(p,result):
    r=result["fall"]
    # Independent observed pressure acting on the dry CAD square.
    flow=read(E/"photon_flow.json")
    beta=flow["cases"]["aged"]["ring_pressure_Pa"][0]*p["area_m2"]/(p["cad_dry_kg"]*flow["gravity_m_s2"])
    gm=p["GM_sun_m3_s2"]
    truth=reference(r["start"],gm,beta*gm,0,20*DAY,p["G_m3_kg_s2"])
    error=np.linalg.norm(truth[:3]-np.array(r["end"][:3]))
    print(f"CAD 20 days: r={r['sample']['radius']:.8f} AU, reference position difference {error:.1f} m")
    assert r["sample"]["radius"]<.65 and r["sample"]["beta"]==pytest.approx(beta,rel=1e-7)
    assert error/p["AU_m"]<1e-6
    assert r["operating"]==0 and r["force"]==0 and r["loss"]["time"]==0
    assert r["pull"]>r["force"] and r["localAcceleration"]>0 and r["distance"]>0 and r["velocity"]>0
    assert result["impact"]["finite"] and result["impact"]["impacted"]==result["impact"]["n"]


def test_collector_against_reference(p,result):
    r=result["fresh"]
    beta=p["collector_budget_beta"]*p["grown_kg"]/p["collector_kg"]
    radius=.82*p["AU_m"]
    v=math.sqrt(p["GM_sun_m3_s2"]*(1-beta)/radius)
    inc=math.radians(2)-math.acos(p["solar_axis"][2])
    start=[radius,0,0,0,v*math.sin(inc),v*math.cos(inc)]
    assert result["doubleAreaBeta"]==pytest.approx(2*beta)
    truth=reference(start,p["GM_sun_m3_s2"],beta*p["GM_sun_m3_s2"],r["a"],r["seconds"],p["G_m3_kg_s2"])
    error=np.linalg.norm(truth[:3]-np.array(r["collectorEnd"][:3]))/p["AU_m"]
    print(f"Collector: beta {beta:.9f}, 60-day reference position difference {error:.8f} AU")
    assert error<2.5e-5 and r["col"]["beta"]==pytest.approx(beta)


def test_partial_failure_and_control_limits(result):
    m=result["mixed"]
    assert 0<m["operating"]<m["n"] and 0<m["force"]<result["aged"]["force"]
    assert result["ballastLimit"]["ballast"]==pytest.approx(120)
    assert result["ballastLimit"]["beta"]>1 and result["ballastLimit"]["status"]==2
    assert result["optics"]==pytest.approx([2,1,5/3,0])
    assert result["foldCheck"]<result["nominalBeta"]


def test_stellar_impulse_after_accretion(p,result):
    # For radial infall at constant beta the gravitational impulse on the
    # Sun is -m v/(1-beta). Accretion adds the arriving momentum m v.
    flow=read(E/"photon_flow.json")
    pressure=np.array(flow["cases"]["aged"]["ring_pressure_Pa"])
    dry=p["cad_dry_kg"]
    beta=pressure*p["area_m2"]/(flow["gravity_m_s2"]*dry)
    r0=p["radius_AU"]*p["AU_m"]
    terminal_speed=np.sqrt(2*p["GM_sun_m3_s2"]*(1-beta)*(1/p["R_sun_m"]-1/r0))
    real=2*math.pi*r0**2*(1-math.cos(math.radians(p["rim_deg"])))/p["slot_pitch_m"]**2
    cos_lat=np.array(p["aged_cos_colatitude"])
    expected=(dry*real*p["G_m3_kg_s2"]/p["GM_sun_m3_s2"]
              *np.mean(cos_lat*terminal_speed*beta/(1-beta)))
    impact=result["impact"]
    print(f"After accretion: Sun velocity {impact['velocity']:.7e} m/s, analytic {expected:.7e} m/s")
    assert impact["acceleration"]==0
    assert impact["velocity"]==pytest.approx(expected,rel=.001)


def test_zero_thrust_oddity(p, result):
    case = result["oddity"]
    assert case["force"] == 0
    assert case["acceleration"] == pytest.approx(6.825e-13, rel=.00005)
    assert case["acceleration"] == pytest.approx(case["debrisPull"]*p["G_m3_kg_s2"]/p["GM_sun_m3_s2"])
    print("Day 41.3423, zero thrust:", case)


@pytest.fixture(scope="module")
def solar():
    return json.loads(subprocess.check_output(["node", str(LIVE/"tests/solar-probe.mjs")], text=True))


def test_planetary_gravity_in_sun_frame(solar, p):
    # The Sun feels all planets and the engine. Every planet feels the
    # other eight bodies. Translating-frame acceleration cancels in differences.
    r = np.array(solar["launchPos"]).reshape(9, 3)
    acc = np.array(solar["launchAcc"]).reshape(9, 3)
    gm = np.array([p["GM_sun_m3_s2"]] + [x["gm_km3_s2"]*1e9 for x in p["planets"]])
    truth = np.zeros((9, 3))
    for i in range(9):
        for j in range(9):
            if i != j:
                d = r[j]-r[i]
                truth[i] += gm[j]*d/np.linalg.norm(d)**3 * DAY**2/p["AU_m"]**3
    truth[0] += np.array(p["solar_axis"])*p["fresh_push_N"]*p["G_m3_kg_s2"]/gm[0]*DAY**2/p["AU_m"]
    np.testing.assert_allclose(acc-acc[0], truth-truth[0], rtol=2e-14, atol=1e-19)
    assert np.dot(solar["delta"], p["solar_axis"]) < -.20


def test_ten_thousand_years_under_thrust(solar):
    assert solar["maxDa"] < .01
    assert solar["maxDe"] < .05
    assert solar["maxEnergy"] < 5e-6
    assert solar["maxMomentum"] < 1e-20
    print("10 kyr peaks:", {k:solar[k] for k in ("maxDa","maxDe","maxEnergy","maxMomentum")})


def test_hybrid_fifty_million_years_and_return(solar):
    assert max(solar["hybridDa"], solar["hybridDe"]) < 2e-12
    assert 28000 < solar["resumeJump"] < 31000  # Earth moves one second on resuming N-body


@pytest.mark.parametrize("age", ["fresh", "aged"])
def test_planetary_inertia_against_v5(solar, age):
    ledgers=read(E/"mission_trace.json")["series"]
    push,travel=(solar["profiles"][age+mode] for mode in ("push", "brake"))
    fraction=travel["massFraction"]
    assert fraction == pytest.approx(.99865997)
    assert push["mid"]["x"]/fraction == pytest.approx(ledgers[age+"_push"]["samples"][10][1])
    assert travel["mid"]["x"] == pytest.approx(2.185)
    end=travel["end"]
    assert end["x"] == pytest.approx(4.37)
    assert end["remaining"] < 1e-12 and end["v"] == end["force"] == 0
    assert end["t"]/(YEAR*1e6)*math.sqrt(fraction) == pytest.approx(2*ledgers[age+"_brake"]["reversal_Myr"])
    assert push["mid"]["remaining"] > 4.37
    print(age, "coupled 10 Myr ly / braked Myr:", push["mid"]["x"], end["t"]/(YEAR*1e6))


def test_whole_sun_and_clear_corridor(solar, p):
    assert min(solar["bins"]) >= 10 and sum(solar["bins"]) == 3072
    lanes = np.array(solar["lanes"])
    assert len(set(lanes[:, 2])) == len(lanes) == 48
    assert min(np.diff(lanes[:, 0]))*p["AU_m"] > 2000
    assert solar["minR"] >= .82 > p["radius_AU"]
    assert math.degrees(max(lanes[:12, 1])) <= 12.00001
    assert 80 < math.degrees(max(lanes[:, 1])) <= 84.00001
    assert solar["maxLatitude"] <= solar["maxPlane"] < 85
