"""End-use energy and migration of a complete, repairable, serial-numbered local load."""
import math
from r2_io import *
from r2_host import host
HRS=YEAR/3600
LEG=peer('mercury/out/mercury_r1.json')
OLDLOG=peer('logistics/notes/r1/logistics.json')['mercury_to_ring']
M=LEG['material_inventory']['planning_accessible_ore_kg']
R1=LEG['collector_and_transfer_recipe_per_kg_installed_before_losses']
SIGNS=['engine','Mercury','Moon','compute','Earth']

def charges(radius,site):
    # Scaled R1 ledger rates. No positive-receipt or trajectory credit from scaling.
    v0=math.sqrt(GM/(.3871*AU));v1=math.sqrt(GM/(radius*AU));dt=math.hypot(v0-v1,math.sqrt(v0*v1)*math.radians(7.))
    dv=(OLDLOG['tug_total_kms']*1000-
       math.hypot(v0-math.sqrt(GM/(.94*AU)),math.sqrt(v0*math.sqrt(GM/(.94*AU)))*math.radians(7.))+dt)
    # Normalize the non-linear propellant/energy scaling to the actual R1 transfer.
    ve=30000.; ratio=math.expm1(dv/ve)/math.expm1(OLDLOG['tug_total_kms']*1000/ve)
    if site=='LEO':
        # Co-passenger allocation: 50 kg methalox/kg accepted payload, O/F 3.6,
        # methane 50 MJ/kg. Dedicated campaign is debited by its own LOG manifest below.
        return dict(factory_kWh_per_kg=R1['factory_electric_MJ']/3.6,
            freight_electric_kWh_per_kg=0.,primary_fuel_kWh_per_kg=50*50/4.6/3.6,
            transfer_prop_import_kg_per_kg=0.,transit_yr=.04,origin='Earth',method='shared-launch scenario; full launcher assessed separately')
    return dict(factory_kWh_per_kg=R1['factory_electric_MJ']/3.6,
        freight_electric_kWh_per_kg=(R1['freight_electric_MJ']+LEG['transfer']['sep_electric_MJ_per_kg_kit']*ratio)/3.6,
        primary_fuel_kWh_per_kg=0.,transfer_prop_import_kg_per_kg=LEG['transfer']['propellant_kg_per_kg_kit']*ratio+
        LEG['transfer']['tug_kg_per_kg']*LEG['transfer']['tug_dry_import_fraction'],
        transit_yr=OLDLOG['minimum_power_limited_years']*ratio,origin='Mercury',method='R1 normalized SEP comparison pending accepted R2 leg; one-way carrier included.')
