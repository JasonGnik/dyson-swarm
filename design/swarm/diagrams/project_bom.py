"""Join the project BOM's localized flight article to COL's stock assignment by part name."""
from collections import Counter
from data import check

def sourced_parts(d):
    localized={part['name']:part for part in d.local['parts']}
    if d.bom is None:
        return [(p,p['earth_kg'],p['mercury_kg']) for p in localized.values()]
    rows=d.bom['article_catalog']['industrial_generator']
    assert {r['part'] for r in rows}==set(localized) and len(rows)==len(localized)
    totals=Counter()
    joined=[]
    for row in rows:
        part=localized[row['part']]
        mass=row['total_mass_kg'];check(mass,part['mass_kg'],'kg')
        shares=row['source_body_mass_fraction']
        check(sum(shares.values()),1,'')
        earth=mass*shares.get('Earth',0);mercury=mass*shares.get('Mercury',0)
        check(earth,part['earth_kg'],'kg');check(mercury,part['mercury_kg'],'kg')
        joined.append((part,earth,mercury))
        totals.update({'Earth':earth,'Mercury':mercury})
    case=d.bom['scenarios']['one_industrial_generator']
    for body,kg in case['mass_by_source_body_kg'].items():check(totals[body],kg,'kg')
    check(sum(totals.values()),case['total_mass_kg'],'kg')
    return joined
