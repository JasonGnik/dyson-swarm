"""Audit published unit declarations without silently declaring unlabeled fields dimensionless."""
import math
import json
import re
from collections import Counter
from functools import lru_cache
from ledger import Q_
from field_units import GROUPS

# Explicit producer notations. The longest matching token sequence wins.
UNITS={
    "W_m2":"W/m²","W_kg":"W/kg","kg_W":"kg/W","kg_yr":"kg/yr","kg_h":"kg/h","kg_s":"kg/s",
    "t_yr":"tonne/yr","kg_m2":"kg/m²","kg_m3":"kg/m³","MJ_kg":"MJ/kg","kWh_kg":"kWh/kg",
    "m_s_yr":"m/s/yr","m_s2":"m/s²","ms2":"m/s²","km_s":"km/s","m_s":"m/s","kms":"km/s",
    "m2_yr":"m²/yr","m2_h":"m²/h","m2_K_W":"m²*K/W","J_kg":"J/kg","kg_kW":"kg/kW",
    "kg_per_second":"kg/s","A_m2":"A/m²","km2":"km²","Nms":"N*m*s","Nm":"N*m","ohm_m":"ohm*m",
    "m2":"m²","m3":"m³","mm2":"mm²","AU":"au","au":"au","km":"km","m":"m","mm":"mm",
    "GWh":"GWh","GJ":"GJ","kN":"kN","kPa":"kPa","MW":"MW","kW_yr":"kW/yr","kg_year":"kg/yr","Wh":"Wh","kW_per_year":"kW/yr","g":"g","um":"um","kg":"kg","t":"metric_ton","K":"K","deg":"degree","rad":"rad","W":"W",
    "kW":"kW","GW":"GW","J":"J","MJ":"MJ","TJ":"TJ","kWh":"kWh","MWh":"MWh","Pa":"Pa",
    "MPa":"MPa","N":"N","s":"s","yr":"yr","h":"h","day":"day","days":"day","year":"yr",
    "years":"yr","V":"volt","A":"ampere","Hz":"Hz","ohm":"ohm","W_per_m2":"W/m²","W_per_kg":"W/kg",
    "MJ_per_kg":"MJ/kg","kWh_per_kg":"kWh/kg","kWh_per_m2":"kWh/m²","kg_per_yr":"kg/yr",
    "annual_kg":"kg/yr","kg_per_kg":"dimensionless","USD":"USD","USD_per_t":"USD/tonne",
    "kg_per_annual_kg":"yr","kg_per_annual_m2":"kg*yr/m²","per_yr":"1/yr","kW_per_kg":"kW/kg",
    "m_s_per_yr":"m/s/yr","kg_per_kit":"kg","AU2":"au²","m2_kg":"m²/kg","g_m2":"g/m²",
    "s_yr":"s/yr","kg_per_day":"kg/day","K_W":"K/W","W_m2_K4":"W/m²/K^4",
}
# Treat nominal currency as its own dimension within this registry.
try:
    Q_(1,"USD")
except Exception:
    Q_._REGISTRY.define("USD = [currency]")
UNIT_PAT=re.compile(r"(?:^|_)("+"|".join(sorted(UNITS,key=len,reverse=True))+r")(?=_|$)")
ONE="dimensionless"
EXACT={
    "flux":"W/m²","mass":"kg","area":"m²","ring":"au","life":"yr","gross":"W","dc":"W","beam":"W",
    "materials":"kg","composition":ONE,"material_mass_fractions":ONE,"radius_AU":"au","sunlight_to_lift":ONE,
    "capture":ONE,"tau":ONE,"mean_beta":ONE,"beta_srp":ONE,"mercury_payload_capacity_t":"tonne",
    "installed_fraction_mercury":ONE,"captured_fraction_L_sun":ONE,"wavelength_m":"m",
    "maximum_annual_orbit_error_probability_assumption":ONE,"specific_lift_work_J_kg":"J/kg",
    "max_fraction_unbalanced_exhaust_to_preserve_photon_delta_sign":ONE,"P_sun_intercepted_W":"W",
    "thermal_fraction_outward":ONE,"turns":ONE,"years_after_seed_arrival":"yr","surface":"tonne",
    "bounds_AU":"au","kg_per_yr_for_PW_added_electric_per_year":"kg/yr","early_doubling_yr":"yr",
    "mean_slots":ONE,"recovered_by_element_kg_during_year":"kg","tanker_lanes":ONE,
    "seed_departure_years":"yr","cap_incremental_radial_force_fraction":ONE,
    "required_area_over_full_shell":ONE,"areas_m2":"m²","DC_over_source_DC":ONE,"current_A_total":"A",
    "Hohmann_days":"day","factory_electric_MJ":"MJ","years_half_open":"yr","phase_windows_central_start_year":"yr",
    "one_AU_one_MW_receiver_standby_sensitivity":None,
}
EXACT.update(dict(EROI=ONE,mu=ONE,accepted_yield=ONE,solar_multiplier=ONE,angle_wing_IR="W/m²",generation=ONE,
                  damaging_fragments=ONE,full_density_one_generation=ONE,assembly_hours_through_life="hour",
                  first_seed_commission="year",first_granddaughter_acceptance="year"))
EXACT.update({name:unit for unit,names in GROUPS.items() for name in names.split()})
DIMENSIONLESS=re.compile(r"(?:^|_)(?:fraction|efficiency|retention|ratio|beta|duty|capture|count|counts|tiles|rings|probability|utilization|share|albedo|sigma1|clear|optical_depth|cases|slots|multiples|epochs|samples|equivalents|factor|multiplier)(?:_|$)")
# Unitized numeric-key dictionaries and tuple columns have specific scope.
TUPLES={"earth_mercury_hohmann_departure_arrival_kms_coast_days":["km/s","km/s","day"],
        "ring_hohmann_kms_kms_days":["km/s","km/s","day"],
        "field_parts":[None,None,None,ONE,"kg"],"surface":["tonne",ONE],
        "staging_orbit":["tonne",ONE],"crew":["tonne",ONE]}
@lru_cache(maxsize=12000)
def scalar_unit(key):
    if key in EXACT:
        return EXACT[key]
    # Fraction over a named dimensional denominator is dimensionless only for specific names.
    if key.endswith(("_over_L","_over_L_sun","_fraction_mercury","_over_planning_accessible")):
        return ONE
    match=UNIT_PAT.search(key)
    if match:
        return UNITS[match[1]]
    if DIMENSIONLESS.search(key):
        return ONE
    return None

def scan_units(doc):
    totals=Counter()
    missing=Counter()
    errors=[]
    batches={}
    def issue(path,msg):
        totals["errors"]+=1
        if len(errors)<40: errors.append({"path":path,"error":str(msg)})
    def verify(value,unit,expected,path):
        if not math.isfinite(value):
            issue(path,"non-finite magnitude")
            return
        try:
            pair=(unit,expected)
            if pair not in batches:
                Q_(value,unit).to(expected or unit)
                batches[pair]=[]
            batches[pair].append(value)
            totals["parsed_numeric"]+=1
        except Exception as exc:
            issue(path,exc)
    def visit(o,path,key="",inherited=None):
        if isinstance(o,dict):
            for val,unitkey in [("magnitude","units"),("value","unit"),("absolute_residual","units")]:
                if val in o and unitkey in o:
                    unit=o[unitkey]
                    if val=="absolute_residual":
                        inherited="kg" if key in ("materials to installed wet","line items to installed wet") else ("W" if key=="irradiance area luminosity" or key.endswith(("gross DC to loads","incident flux to exits","thermal port to radiator")) else inherited)
                    if not isinstance(unit,str):
                        issue(path,"unit must be text")
                    else:
                        def tagged(v):
                            if isinstance(v,list):
                                for child in v:tagged(child)
                            elif type(v) in (int,float):
                                totals["numeric_leaves"]+=1
                                verify(v,unit,inherited,path)
                                if not inherited:totals["explicit_without_dimension_contract"]+=1
                            else:issue(path,"invalid tagged magnitude")
                        tagged(o[val])
                    for k,v in o.items():
                        if k not in (val,unitkey):visit(v,path+"/"+k,k,scalar_unit(k))
                    return
            for k,v in o.items():
                # Unit inheritance is for maps of measurements, e.g. material names
                # including elemental V, K and N, which also happen to be unit symbols.
                map_value=inherited and (type(v) in (float,int) or isinstance(v,list)) and (
                    key.endswith(("_kg","_W","_kW","_kWh","_t","_yr","_kg_h","_kg_yr","_during_year","_USD","_m_s_yr","_kms","_year","_years")) or
                    key in {"materials","composition","years_half_open","early_doubling_time_yr","hardware_units","component_shipping_dims_m","tug_local_elements_per_kg_dry","product_by_element_kg_per_kit","delivered_to_lift","wing_equilibrium_K","unallocated_grade_specific_electrolysis_kWh_per_kg_contained_metal"} or
                    key.endswith("_K") and k.isdigit())
                u=inherited if map_value else scalar_unit(k)
                if key=="angle_wing_IR" and k.isdigit():u="W/m²"
                if "/genealogy/" in path and k in ("factory","parent","generation"):u=ONE
                if "/orders_by_year/" in path and type(v) in (float,int):u=ONE
                if "/stock_balance_by_SKU/" in path and k in ("received","remaining","issued","expired"):u=ONE
                if key=="low_flux_comparison" and k in {"optical","rectenna","earth"}:
                    u=ONE
                if k=="minimum" and "/cases_by_elevation_deg/" in path: u=ONE
                if k=="crew" and not isinstance(v,list): u=ONE
                visit(v,path+"/"+k,k,u)
        elif isinstance(o,list):
            for i,v in enumerate(o):
                u=inherited
                if key in TUPLES and not isinstance(v,(dict,list)) and i<len(TUPLES[key]):
                    u=TUPLES[key][i]
                visit(v,path+"/[]",key,u)
        elif type(o) in (float,int):
            totals["numeric_leaves"]+=1
            if inherited:verify(o,inherited,inherited,path)
            elif not math.isfinite(o):issue(path,"non-finite scalar")
            else:missing[path]+=1
        elif isinstance(o,str) and key in {"dims","dimensions","dimensions_mm","dimensions_m","envelope_m"} and re.search(r"\d",o):
            # Only a full numeric dimension chain is unambiguous. Mixed strings may also contain
            # counts, angles, cross sections and equipment ratings alongside physical lengths.
            factor="mm" if key=="dimensions_mm" else "m"
            if re.fullmatch(r"\s*\d+(?:\.\d+)?(?:\s*[x×]\s*\d+(?:\.\d+)?){1,3}\s*",o) and key in {"dimensions_m","dimensions_mm","envelope_m"}:
                for n in re.split(r"\s*[x×]\s*",o): verify(float(n),factor,"m",path)
            else:
                totals["untyped_drawing_strings"]=totals.get("untyped_drawing_strings",0)+1
                missing[path+" [drawing text]"]+=1
        elif isinstance(o,str) and inherited and re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\s+[^\s]+",o):
            try:
                q=Q_(o)
            except Exception as exc:
                issue(path,exc)
                return
            verify(q.m,str(q.units),inherited,path)
    visit(doc,"")
    import numpy as np
    for (unit,expected),magnitudes in batches.items():
        converted=Q_(np.asarray(magnitudes,dtype=float),unit).to(expected or unit)
        if not np.isfinite(converted.magnitude).all():issue(unit,"nonfinite magnitude after Pint conversion")
    return dict(totals),dict(missing),errors

def units(a,owner,files):
    for path in files:
        a.context(owner,path)
        totals,unknown,errors=scan_units(a.read(path))
        a.row("FAIL" if errors else ("WARN" if unknown or totals.get("explicit_without_dimension_contract") else "PASS"),
              "Unit coverage "+path.split("/")[-1],"Parsed named dimensions and homogeneous numeric arrays with Pint. Unresolved fields and mixed drawing strings are listed by path in JSON. Embedded narrative is outside scalar coverage.",
              dict(**totals,unresolved_values=sum(unknown.values()),unresolved_paths=unknown,errors_sample=errors),
              "Publish field units or a typed column schema and correct any incompatible declarations." if errors or unknown else None)

URL=re.compile(r'https?://[^\s)>|]+')
CLAIM=re.compile(r'\b(?:measured|reported|demonstrated|demonstration|observed|inferred|published|datasheet|NASA|ESA|NIST|JPL|experiment|found|Apollo|measures|reports|ICNIRP)\b',re.I)
def literature(a,owner):
    sub=a.root/owner
    files=sorted((sub/"notes").glob("*.md"))+list(sub.glob("params.yaml"))+sorted((sub/"calcs").glob("*.py"))
    missing=[]
    urls=set()
    assessed=0
    for f in files:
        for n,line in enumerate(f.read_text().splitlines(),1):
            found=URL.findall(line)
            urls.update(found)
            clean=URL.sub("",line)
            if not re.search(r'\d',clean) or not CLAIM.search(clean):
                continue
            assessed+=1
            if not found:
                missing.append(f"{f.relative_to(a.root)}:{n}")
    # Raw document prose and source-attributed JSON records can contain values absent from notes.
    def records(value,path):
        nonlocal assessed
        if isinstance(value,dict):
            for k,v in value.items():records(v,path+"/"+k)
        elif isinstance(value,list):
            for i,v in enumerate(value):records(v,path+"/"+str(i))
        elif isinstance(value,str):
            found=URL.findall(value);urls.update(found)
            clean=URL.sub("",value)
            if re.search(r"\d",clean) and CLAIM.search(clean):
                assessed+=1
                if not found:missing.append(path)
    for publication in sorted((sub/"out").glob("*.json")):
        key=str(publication.relative_to(a.root));records(a.read(key),key+"#")
    a.context(owner,*[str(f.relative_to(a.root)) for f in files if f.suffix==".md"])
    a.row("WARN" if missing or not files else "PASS","Literature claim URL scan",
          "Numeric lines with literature attribution cues require a URL on that line for automatic traceability. Nearby references, modeled comparisons and ambiguous claims need review. This lexical screen cannot establish completeness or authenticate a paper.",
          dict(candidate_lines=assessed,unique_URLs=len(urls),without_inline_URL=len(missing),review_locations=missing))
