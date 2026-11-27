"""Independent acceptance and conservation checks for FILM and the conditional ENG case."""
from math import isclose
from urllib.parse import urlparse

FILM = "engine/film_life/out/film_life.json"
CAP = "engine/cap_v5/out/cap_v5.json"


def equal(actual, expected):
    if not isclose(actual, expected, rel_tol=2e-7, abs_tol=1e-12):
        raise ValueError(f"Recorded {actual:g}, independently calculated {expected:g}")


def evaluate(suite, Q):
    def inventory():
        data = suite.read(FILM)["baseline_inventory"]
        stock = Q(data["active_mass_kg"] / data["availability"], "kg")
        equal(data["stock_with_reserve_kg"], stock.magnitude)
        horizon = Q(data["horizon_yr"], "yr")
        if not data["rows"]:
            raise ValueError("Empty lifetime grid")
        for row in data["rows"]:
            rate = stock / Q(row["life_yr"], "yr")
            equal(row["gross_replacement_kg_s"], rate.m_as("kg/s"))
            makeup = rate * (1 - row["net_recovery"])
            ore = (stock + makeup * horizon) / data["ore_yield"]
            equal(row["ore_Mercury_including_initial_10Myr"], ore.m_as("kg") / data["mercury_mass_kg"])
        return f"Reconstructed first stock, finished turnover and virgin ore for {len(data['rows'])} recovery/life combinations."

    def optics():
        cap = suite.read(CAP)
        for key in ("polar", "aged", "narrow_rim_fresh", "narrow_rim_aged"):
            case = cap[key]
            equal(sum(case[k] for k in ("direct_escape_L","reflected_escape_L","IR_escape_L")), 1)
            equal(case["acceleration_m_s2"], (Q(case["thrust_N"], "N") / suite.M).m_as("m/s**2"))
            rings = case["rings_rim_to_pole"]
            density = rings["loading_g_m2"]
            if len(density) != cap["ring_count"]:
                raise ValueError(f"Missing rings in {key}")
            mass = Q(sum(density) / len(density), "g/m**2") * Q(case["tile_planform_area_m2"], "m**2")
            equal(case["mass_kg"], mass.m_as("kg"))
            for obs in [case["earth"], *case["earth_latitude_radius_grid"]]:
                equal((1 - obs["block_direct_fraction"]) * obs["direct_over_bare"] + sum(obs["ir_by_class_face"]), 1)
            if max(abs(x+y) for x,y in zip(rings["solar_lateral_over_bare"],rings["IR_lateral_over_bare"],strict=True)) > 2e-5:
                raise ValueError(f"Unbalanced meridional force in {key}")
        return "Four polar/mission and age combinations close escaping light, ring mass, thrust/solar mass, lateral force and direct-disk plus infrared balances."

    def mission():
        c = suite.read(CAP)
        for age, key in (("fresh","narrow_rim_fresh"),("aged","narrow_rim_aged")):
            travel = 2 * (Q(4.37,"light_year") / Q(c[key]["acceleration_m_s2"],"m/s**2"))**0.5
            equal(c["mission"][age]["ideal_4_37_ly_brake_time_Myr"], travel.m_as("Myr"))
        return "Separate narrow-rim acceleration gives the recorded fixed-distance push/brake clocks."

    def service():
        row = suite.read(CAP)["service"]
        equal(row["gross_processing_kg_s"], sum(row[k] for k in ("panel_retirement_kg_s","skin_processed_kg_s","robot_retirement_kg_s")))
        equal(row["total_ore_Mercury"], sum(row[k] for k in ("inventory_Mercury","skin_process_Mercury","robots_Mercury","in_service_Mercury")))
        equal(row["four_tile_demo_static_margin_kg"],row["four_tile_borne_mass_with_1pct_uniform_shadow_and_headroom_kg"]-row["proposed_borne_kg"])
        return "Retirement, resurfacing, carriage processing, ore losses and four-tile borne load cross-foot."

    def selection():
        p = suite.params["case_S_review"]
        c = suite.read(p["conditional_reference"])
        if c["decision"] != "ADOPT_V5_CONDITIONAL_MODEL_REFERENCE" or p["qualified"] or c["qualified_design"]:
            raise ValueError("Selection and qualification columns disagree")
        return "Selected model is conditional. Flight qualification remains open."

    def sources():
        sources = suite.read(FILM)["sources"]
        for k in ("wind","spectrum","MISSE","oxide_yields"):
            u = urlparse(sources[k])
            if u.scheme != "https" or not u.hostname:
                raise ValueError(f"Missing external source for {k}")
        return "FILM identifies the wind, spectrum, exposure and erosion datasets."

    for name, fn, source in (("Film retirement grid", inventory, FILM), ("Energy, mass, force and Earth heat", optics,CAP),
                             ("Mission time and units", mission,CAP), ("Service accounting", service,CAP),
                             ("Selection and flight status",selection,CAP), ("Material data provenance",sources,FILM)):
        suite.check("November review / "+name,fn)
        suite.results[-1]["source"] = source
    suite.results.append(dict(check="November review / aged optical surface qualification",status="KNOWN_LIMIT",
        message="The material exposure and collection tests needed for fifty-year structures and usable surface recovery remain outstanding.",source=FILM))
