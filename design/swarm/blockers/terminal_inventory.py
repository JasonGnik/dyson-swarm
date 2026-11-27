"""Terminal utility inventory independent of the freight growth scenario."""
FULL_BLOCKS = 6
PILOT_BLOCKS = 2

def utility_parts(parts):
    counts={"shielded cooling panel":400,"pump and shade station":80,
            "bus isolation and power equipment":4,"covered receiving and inspection bay":2,
            "cargo handling and metrology cart":4,"return-goods and critical spares store":2,
            "utility trenches and powered connectors":4}
    rows=[]
    for p in parts:
        if p["part"] in counts:
            n=counts[p["part"]]
            rows.append(dict(component=p["part"],count_per_block=n,dimensions_m=p["dimensions"],
                        material=p["material"],each_kg=p["each_kg"],district_count=n*FULL_BLOCKS,
                        district_kg=n*FULL_BLOCKS*p["each_kg"],
                        district_earth_kg=n*FULL_BLOCKS*p["each_kg"]*(1-p["local_fraction"])))
    assert len(rows)==len(counts)
    return rows


def first_port(parts, full_budget_kg):
    utility = utility_parts(parts)
    deferred_share = (FULL_BLOCKS-PILOT_BLOCKS)/FULL_BLOCKS
    return (full_budget_kg - deferred_share*sum(row["district_kg"] for row in utility),
            .30*full_budget_kg - deferred_share*sum(row["district_earth_kg"] for row in utility))
