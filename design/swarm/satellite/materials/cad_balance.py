"""Recompute row-level stock from STEP readback and keep supplier masses distinct."""
import hashlib
import math
from collections import defaultdict

from build import close, read


def attach_cad(parts, changes, directory):
    doc = read(directory / "mass_properties.json")
    step_path = directory / "pair.step"
    with step_path.open("rb") as step:
        digest = hashlib.file_digest(step, "sha256").hexdigest()
    if digest != doc["step_sha256"]:
        raise ValueError("CAD mass report describes a different STEP file")
    # STEP, the density ledger and the authored geometry must represent one build.
    for file, expected in doc.get("source_sha256", {}).items():
        source = directory.parents[2] / file
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"CAD source changed after the STEP was generated: {file}")
    by_name = {row["name"]: row for row in parts.values()}
    drawn = defaultdict(lambda: {"stock": defaultdict(float), "allowance": 0.0, "definitions": []})
    seen = set()
    for d in doc["definitions"]:
        if d["name"] in seen or d["qty"] < 1 or not math.isfinite(d["volume_mm3"]) or d["volume_mm3"] <= 0:
            raise ValueError(f"Invalid or duplicate drawn definition {d['name']}")
        seen.add(d["name"])
        name = d["budget_row"]
        if name not in by_name:
            raise ValueError(f"Unassigned CAD stock: {d['name']} charged to {name}")
        measurement = drawn[name]
        if d["source"] == "b_rep":
            mass = d["qty"] * d["volume_mm3"] * 1e-9 * d["density_kg_m3"]
            close(mass, d["mass_kg"], d["name"])
            measurement["stock"][d["material"]] += mass
        elif d["source"] == "vendor_allowance":
            measurement["allowance"] += d["mass_kg"]
        else:
            raise ValueError(f"Unknown CAD mass source: {d['source']}")
        measurement["definitions"].append(d["name"])
    basis_mass = sum(p["mass_kg"] for p in by_name.values())
    close(basis_mass, doc["gate"]["independent_procurement_kg"], "current CAD comparison purchase estimate")
    charged = 0.0
    allowances = 0.0
    geometry = 0.0
    reconciliation = []
    for name, row in by_name.items():
        item = drawn[name]
        if not item["definitions"]:
            raise ValueError(f"Installed component has no drawn representation: {name}")
        stock = math.fsum(item["stock"].values())
        estimate = stock + item["allowance"]
        geometry += stock
        allowances += item["allowance"]
        close(estimate, doc["rows"][name]["cad_kg"], f"CAD estimate for {name}")
        budget = row["mass_kg"]
        close(budget, doc["rows"][name]["budget_kg"], f"current CAD comparison purchase row for {name}")
        increase = max(0., estimate - budget)
        if increase > 1e-8:
            row["mass_kg"] = estimate
            row["unit_mass_kg"] = estimate / row["count"]
            charged += increase
            changes.append({
                "id": row["id"], "old_count": row["count"], "new_count": row["count"],
                "old_mass_kg": budget, "new_mass_kg": estimate,
                "reason": "The as-drawn stock and assigned equipment exceed the component's current mass estimate.",
            })
        reconciliation.append({
            "id": row["id"], "basis_kg": budget, "as_drawn_stock_kg": stock,
            "as_drawn_material_kg": dict(item["stock"]), "assigned_equipment_kg": item["allowance"],
            "as_drawn_estimate_kg": estimate, "cad_minus_basis_kg": estimate - budget,
            "carried_mass_kg": row["mass_kg"],
            "unresolved_allowance_kg": max(0., budget - estimate),
            "representation": list(item["definitions"]),
        })
        # Inventory follows measured material wherever stock is represented. Material
        # composition of bought equipment and withheld margin remains an assumption.
        source_mix = row["composition_mass_fraction"]
        modelled = defaultdict(float)
        for material, amount in item["stock"].items():
            modelled[material] += amount
        estimated = row["mass_kg"] - stock
        if estimated < -1e-8:
            raise ValueError(f"Stock exceeds carried mass for {name}")
        for material, fraction in source_mix.items():
            modelled[material] += max(0., estimated) * fraction
        row["composition_mass_fraction"] = {k: v / row["mass_kg"] for k, v in modelled.items() if v > 0}
        row["material_basis"] = "STEP stock by material type plus the engineering recipe on supplier equipment and residual provision. Grouped material and elemental bin names follow the applicable source."
        row["as_drawn_reference"] = "satellite/cad/mass_properties.json / rows / " + name
    close(geometry, doc["material_geometry_kg"], "B-rep material total")
    close(allowances, doc["equipment_allowance_kg"], "equipment mass total")
    close(geometry + allowances, doc["mass_kg"], "whole-assembly STEP-derived estimate")
    return {
        "scope": "CAD stock is STEP volume times assumed density. CAD assigns supplier allowances to purchased equipment. The independent estimate, prior budget and conservative carried mass have distinct columns.",
        "as_drawn_file_sha256": doc["step_sha256"], "as_drawn_geometry_kg": geometry,
        "as_drawn_equipment_allowance_kg": allowances, "as_drawn_total_kg": geometry + allowances,
        "routing_adjusted_budget_before_cad_kg": basis_mass, "unoffset_overages_kg": charged,
        "retained_undrawn_allowance_kg": math.fsum(r["unresolved_allowance_kg"] for r in reconciliation),
        "cad_owner_gate": doc["gate"], "rows": reconciliation,
    }
