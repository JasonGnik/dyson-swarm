"""Regression and negative controls for the audit. Design failures belong in the report."""
import json
import math
from pathlib import Path
from shutil import copyfile

import pytest
from scipy.special import j0, j1
from ledger import Audit
from links import airy
from metadata import scan_units
from orbit import integrate
from reproduce import ROOT,diff
from run_evals import md,report
from stress import beam_peak
from transport import rocket,transfer
import bom_audit
import collector

def test_unit_contracts_and_material_symbols():
    totals,unknown,errors=scan_units({"materials_by_mass_kg":{"V":1,"K":2},
                        "mean_power_W":{"value":1.5,"unit":"kW"},
                        "pitch_m":{"magnitude":[1,2,3],"units":"km"}})
    assert totals["parsed_numeric"]==6 and not errors and not unknown

@pytest.mark.parametrize("record",[
    {"propellant_kg":{"value":1,"unit":"W"}},
    {"radiator_mean_K":{"magnitude":12,"units":"bogusUnit"}},
    {"length_m":{"magnitude":None,"units":"m"}},
    {"energy_J":float("nan")},
    {"payload_kg":"2 seconds"},
    {"value":1,"unit":None},
])
def test_invalid_dimensions_rejected(record):
    assert scan_units(record)[2]

def test_untyped_does_not_silently_pass():
    totals,missing,errors=scan_units({"brand_new":12,"dims":"0.4 m plate with 3 kg brackets"})
    assert len(missing)==2 and not errors
    assert totals.get("parsed_numeric",0)==0

def test_replay_diff_detects_structural_and_boolean_changes():
    assert list(diff({"a":1.000000000001},{"a":1.}))==[]
    assert list(diff([True],[1]))==["/0"]
    assert list(diff({"a":[1]},{"b":1}))==["/a","/b"]
    assert list(diff(10**18,10**18+1))==[""]

def test_diffraction_against_analytic_encircled_energy():
    for x in (.01,1.,3.8317,9.,20.):
        assert airy(x)==pytest.approx(1-j0(x)**2-j1(x)**2,abs=2e-11)
    assert beam_peak(1,1,20,1,1,1)==pytest.approx(beam_peak(1,1,10,1,1,1)/4)

def test_rocket_and_hohmann_limiting_cases():
    assert rocket(1,0,300)==0
    assert rocket(2,3,300)==pytest.approx(2*rocket(1,3,300))
    v1,v2,days=transfer(1,1)
    assert max(abs(v1),abs(v2))<1e-12 and 182<days<183

def test_nbody_circular_reference_and_timestep():
    no_force=integrate(.94,0,1,24,[])
    assert no_force["max_free_radial_m"]<.01
    assert no_force["peak_ideal_dv_m_s_yr"]==0
    only_light=integrate(.94,.00016,1,24,[])
    assert only_light["peak_ideal_dv_m_s_yr"]>0
    assert only_light["final_free_radial_m"]<0

def test_mutated_collector_parts_and_energy_are_detected():
    a=Audit(ROOT)
    el="collector/out/element.json"
    # Audit.read caches within this instance. The experiment never writes a subsystem file.
    if (ROOT/"collector/round1").is_dir():
        # Run the intentionally corrupted R1 case against its matching archived thermal model.
        remap={el:"collector/round1/out/element.json","collector/params.yaml":"collector/round1/params.yaml",
               "collector/out/verification.json":"collector/round1/out/verification.json",
               "beaming/out/transmitter_spec.json":"beaming/notes/round1/transmitter_spec.json"}
        read=a.read
        a.read=lambda p:read(remap.get(p,p))
    d=a.read(el)
    d["parts"][0]["count"]*=2
    d["end_of_life_balance"]["reflected_W"]*=.99
    collector.evaluate(a)
    failed={r["check"] for r in a.rows if r["status"]=="FAIL"}
    assert {"Parts, assemblies, materials and wet mass","end_of_life_balance energy"}<=failed

def test_program_bom_detects_double_count(tmp_path):
    a=Audit(tmp_path)
    el="collector/out/element.json"
    (tmp_path/el).parent.mkdir(parents=True)
    copyfile(ROOT/el,tmp_path/el)
    b=tmp_path/"bom/out/bom.json"
    b.parent.mkdir(parents=True)
    c=a.read(el)
    element={k:c[k] for k in ["mass_kg","P_electric_W","P_beamed_W","materials_by_mass_kg"]}
    b.write_text(json.dumps(dict(one_collector=element,scenario=dict(total_kg=100,mass_by_subsystem_kg={"a":80,"b":80}))))
    bom_audit.evaluate(a)
    assert any(r["status"]=="FAIL" and r["metrics"]["independent"]==160 for r in a.rows)

def test_report_can_render_orbit_scalars():
    a=Audit(ROOT)
    a.context("collector")
    a.row("PASS","orbit smoke","synthetic circular case",integrate(.94,0,1,12,[]))
    d=report(a.rows,{},[])
    assert "| collector | 1 |" in md(d)
    json.dumps(d,allow_nan=False)

def test_wired_heat_transfer_mutation():
    import wired
    a=Audit(ROOT)
    el="collector/out/element.json"
    c=a.read(el)
    if "PV_to_rack_net_IR_W" not in c.get("operating_point",{}):
        pytest.skip("reciprocal thermal release unavailable")
    from unittest.mock import patch
    ref=c["operating_point"]["PV_to_rack_net_IR_W"]
    c["operating_point"]["PV_to_rack_net_IR_W"]=ref+20000
    dummy={"peak_ideal_dv_m_s_yr":0.0}
    with patch.object(wired,"integrate",return_value=dummy):
        wired.generator(a)
    assert any(r["check"]=="Generator and load energy" and r["status"]=="FAIL" for r in a.rows)

def test_equal_circular_propagation():
    from windows import propagate
    import numpy as np
    radius=1.2e8;mu=1.327e11
    time=2*math.pi*math.sqrt(radius**3/mu)
    outer,velocity=propagate(np.array([radius,0,0]),np.array([0,math.sqrt(mu/radius),0]),time/2,mu)
    assert outer==pytest.approx([-radius,0,0],abs=1e-5)
    assert velocity[1]==pytest.approx(-math.sqrt(mu/radius))

def test_empty_bom_scenario_requires_no_spreadsheet_row(tmp_path):
    a=Audit(tmp_path)
    folder=tmp_path/"bom/out";folder.mkdir(parents=True)
    empty=dict(article_counts={"spare":1},mass_by_subsystem_kg={},mass_by_source_body_kg={},
               total_mass_kg=0,element_kg={},unresolved_material_kg={})
    (folder/"bom.json").write_text(json.dumps(dict(article_catalog={"spare":[]},scenarios={"empty":empty})))
    (folder/"bom.csv").write_text("scenario,count,unit_mass_kg,total_mass_kg\n")
    bom_audit.hierarchical(a)
    assert any(r["status"]=="PASS" and r["check"]=="Spreadsheet scenario totals" for r in a.rows)
    assert not any(r["check"]=="Missing BOM article definitions" for r in a.rows)
