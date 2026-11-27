"""One physical leaf per line. Assemblies are templates; each scenario references them once."""
import csv
import hashlib
import io
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOM = ROOT / 'bom'
sys.path.insert(0, str(ROOT / 'calcs'))
from swarm_common import C, Q_, load_params, save_json

OWNERS = ('collector', 'beaming', 'moon', 'mercury', 'logistics', 'architecture')
BODIES = ('Earth', 'Moon', 'Mercury', 'asteroid', 'unassigned')
P = load_params(BOM / 'params.yaml')
ELEMENTS = set('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split())


def close(actual, expected, label):
    if not math.isclose(actual, expected, rel_tol=2e-10, abs_tol=1e-7):
        raise ValueError(f'{label}: {actual} vs {expected}')


def snapshot():
    """Read the published R2 handoff; subsequent R3 edits must never change an R2 regeneration."""
    from zipfile import ZipFile
    import yaml
    data, fingerprints = {}, {}
    archive=BOM/'inputs/round2.zip'
    with ZipFile(archive) as z:
        for key in z.namelist():
            raw=z.read(key)
            fingerprints[key]=hashlib.sha256(raw).hexdigest()
            path=Path(key)
            if path.parent.name=='out' and path.suffix=='.json':
                data[key]=json.loads(raw)
            elif path.suffix=='.yaml':
                data[key]=yaml.safe_load(raw)
            elif path.suffix=='.tsv':
                data[key]=list(csv.DictReader(io.StringIO(raw.decode()),delimiter='\t'))
    fingerprints['bom/params.yaml']=hashlib.sha256((BOM/'params.yaml').read_bytes()).hexdigest()
    return data, fingerprints


def default_chemistry(material):
    pure = {'Al strand':'Al', 'oxygen':'O', 'hydrogen':'H', 'xenon':'Xe', 'graphite':'C',
            'Aluminum':'Al', 'aluminium':'Al', 'aluminum':'Al', 'copper':'Cu', 'silicon':'Si'}
    if material == 'methane':
        carbon = 12.011 / (12.011 + 4 * 1.008)
        return {'C':carbon, 'H':1-carbon}
    token = pure.get(material, material)
    if material in ('thin wall Al','Al rod','Al strand','Al box 1 mm wall'):
        return {'Al':1}  # Nominal metal convention for unalloyed material callouts.
    return {token:1} if token in ELEMENTS else {'unspecified mixture':1}


def leaf(owner, assembly, name, count, each, material, source, *, body=None, chem=None,
         mjkg=None, energy_basis='LOG generic hardware trial', dimensions=None, unit='piece'):
    """Fractions describe net mass in one physical piece. Blends with no assay retain their full mass."""
    if count != int(count) or min(count, each) < 0:
        raise ValueError(f'Invalid quantity for {name}: {count} × {each}')
    body = {k:v for k,v in (body or {'Earth':1}).items() if v > 0}
    close(sum(body.values()), 1, name+' source split')
    assert body.keys() <= set(BODIES)
    fractions = chem if chem is not None else default_chemistry(material)
    close(sum(fractions.values()), 1, name+' composition')
    assert min(fractions.values()) >= 0
    mass = int(count)*each
    if mjkg is None:
        mjkg = P['purchased_hardware_MJ_kg']
    if material in ('Xe', 'xenon'):
        mjkg, energy_basis = None, 'supplier air-separation and purification energy unresolved'
    return dict(subsystem=owner, assembly=assembly, part=name, count=int(count), count_unit=unit,
                unit_mass_kg=each, total_mass_kg=mass, material=material, dimensions=dimensions,
                source_body_mass_fraction=body, material_mass_fractions=fractions,
                production_MJ_per_kg=mjkg, production_energy_MJ=None if mjkg is None else mass*mjkg,
                energy_basis=energy_basis, source=source)


class Ledger:
    def __init__(self):
        self.catalog = {}
        self.cases = {}
        self.discrepancies = []

    def article(self, key, rows, expected=None):
        if key in self.catalog:
            raise ValueError(key)
        self.catalog[key] = list(rows)
        if expected is not None:
            close(sum(r['total_mass_kg'] for r in self.catalog[key]), expected, key)
        return key

    def case(self, key, description, items, **metadata):
        items={k:v for k,v in items.items() if v and self.catalog[k]}
        if key in self.cases:
            raise ValueError(key)
        by_owner, elements, unresolved = Counter(), Counter(), Counter()
        by_body = Counter({k:0 for k in BODIES})
        by_element_body = {k:Counter() for k in BODIES}
        unknown_energy = energy = 0.
        for template, number in items.items():
            assert type(number) is int and number >= 0
            for r in self.catalog[template]:
                mass = r['total_mass_kg'] * number
                by_owner[r['subsystem']] += mass
                for b,share in r['source_body_mass_fraction'].items():
                    by_body[b] += mass * share
                    pair=r.get('material_fraction_by_source_body', {}).get(b)
                    composition=pair if pair is not None else {s: share*f for s,f in r['material_mass_fractions'].items()}
                    for symbol, fraction in composition.items():
                        if symbol in ELEMENTS:
                            by_element_body[b][symbol] += mass * fraction
                for symbol, fraction in r['material_mass_fractions'].items():
                    (elements if symbol in ELEMENTS else unresolved)[symbol] += mass * fraction
                if r['production_energy_MJ'] is None:
                    unknown_energy += mass
                else:
                    energy += r['production_energy_MJ'] * number
        mass = sum(by_owner.values())
        close(mass, sum(by_body.values()), key)
        close(mass, sum(elements.values())+sum(unresolved.values()), key)
        case = dict(description=description, article_counts=items, total_mass_kg=mass,
                    mass_by_subsystem_kg=dict(by_owner), mass_by_source_body_kg=dict(by_body),
                    element_kg=dict(elements), unresolved_material_kg=dict(unresolved),
                    element_by_source_body_kg={b:dict(v) for b,v in by_element_body.items()},
                    known_production_energy_MJ=energy, unknown_production_energy_mass_kg=unknown_energy,
                    production_energy_MJ=energy if unknown_energy==0 else None,
                    production_MJ_if_unpriced_mass_at_LOG_generic_rate=energy+P['purchased_hardware_MJ_kg']*unknown_energy,
                    **metadata)
        self.cases[key]=case
        return case


def normalized(rows, owner, section, src, *, local=None, recipes=None, rate=None):
    result=[]
    for p in rows:
        material=p.get('material',p.get('material_or_contents'))
        each=next(float(p[k]) for k in ('unit_mass_kg','unit_kg','each_kg','kg_each') if k in p)
        count=int(p['count'])
        frac=p.get('import_fraction',p.get('import_mass_fraction',1))
        body={'Earth':1} if not local or local=='Earth' else {'Earth':frac,local:1-frac}
        row=leaf(owner,p.get('subsystem',p.get('assembly',section)),p.get('name',p.get('part')),
                 count,each,material,src,body=body,chem=(recipes or {}).get(material),
                 mjkg=rate,energy_basis='MOON pilot trial' if rate==P['lunar_hardware_MJ_kg'] else 'LOG generic hardware trial',
                 dimensions=p.get('dims',p.get('dimensions_m',p.get('dimensions'))))
        for k in ('mass_kg','total_kg','kg_total','installed_kg'):
            if k in p:
                close(row['total_mass_kg'],p[k],row['part'])
        result.append(row)
    return result
