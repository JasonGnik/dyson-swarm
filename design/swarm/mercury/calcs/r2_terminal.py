"""Factory-owned logistics, component inventory and optional conventional-freight queue."""
import math
from r2_physics import YEAR_H

def terminal():
    parts=[('sample, transfer and assay bench',340,'Al frame, glass sample train, purchased analyzer','1.8 x 1.1 x 1.7 m'),
           ('liquefaction and vacuum plant',780,'Al exchanger, imported cold head and pump','2.4 x 1.6 x 1.6 m'),
           ('two independent LOX dewars',740,'Al liners, multilayer insulation, supports','two 2 m3 vessels, 1.7 m diameter external'),
           ('isolated service and control skid',240,'Al piping, purchased oxygen-rated valves and electronics','1.4 x 1.0 x 1.3 m')]
    return dict(owner='Mercury industrial district',handling_hardware_in_base_kg=11000,assumed_handling_kg_yr=120000,
        accelerator_installed_kg=None,accelerator_commissioned_kg_yr=0,accelerator_accepted_flights=0,
        independent_civil_transport_case='Expendable cryogenic parking-orbit carrier, electrical and mass screen only.',
        optional_LOX_works_kg=sum(x[1] for x in parts),purchased_LOX_works_kg=1600,optional_parts=parts,
        storage_max_kg=2*2*.92*1140,allowable_monthly_boiloff_fraction_trial=.03,conditioning_MJ_kg=45,
        shaft_bus_meter='electrical input, liquefaction and port metered once',qualified_O2_kg=0,
        reference_escape_ideal_MJ_kg=.5*4250**2/1e6,reference_120t_per_year_ideal_average_W=.5*4250**2*120000/(3600*YEAR_H))
def queue(common,flight,host,route,site):
    # Reserve the held portfolio first. No shared inbound tonne or work hour can be used twice.
    part=route['comparison'][1]; fmass=flight['mass_kg']; other=part['imported_kg']-flight['purchased_kg']-host['purchased_kg']
    skus={'generator purchased kit':(flight['purchased_kg'],7),'compute purchases and feeder':(host['purchased_kg'],8),
          'carrier incl cryogens, conditioning at vendor expense':(other,1)}
    stock={};order=[];ledger=[];spent=0;expired=0;debit=0;started=None;finished=None
    needs=max(flight['feed_kg']/130,fmass/16,flight['process_electric_MJ']/1980,host['mass_kg']/16)
    for a in common['annual']:
        y=a['year']; cap=10000 if 2070<=y<=2109 else 0
        spare=max(0,cap-common['proposed_receipts_kg_by_year'].get(y,0))
        inbound=0;loss=0;issued=0
        for k,expiry in list(stock.items()):
            if expiry<=y:loss+=skus[k][0];del stock[k]
        if started is None:
            for k,(kg,life) in skus.items():
                if k not in stock and kg<=spare:
                    stock[k]=y+life;inbound+=kg;spare-=kg
                    order.append(dict(order_year=y-2,arrival=y,sku=k,mass_kg=kg,expiry=y+life,owner='optional orbital project'))
            if len(stock)==len(skus) and a['spare_workcell_h']>=needs and a['working_factory_mass_kg']>0:
                issued=sum(skus[k][0] for k in stock);stock.clear()
                # Conservative end-of-year complete, then exclusive yard service and checkout.
                started=y+1;finished=started+part['gross_surface_freight_kg']/120000+part['build_to_checkout_yr']
        spent+=inbound;expired+=loss;debit+=issued
        ledger.append(dict(year=y,receipt_kg=inbound,expired_kg=loss,issued_kg=issued,
           upstream_remaining_kg=spare,stock_kg=sum(skus[k][0] for k in stock),
           orbital_handoff_confirmed=False))
    assert abs(spent-expired-debit-ledger[-1]['stock_kg'])<1e-6
    return dict(case='one optional imported-cryogen lot, conditional 10 t/year contract; zero qualified flight',
        orders=order,annual=ledger,kit_ready_year=started,yard_occupation_yr=part['gross_surface_freight_kg']/120000,
        conditional_checkout_year=finished,qualified_checkout_year=None,consignment_fabrication_h_required=needs,
        owner_of_wear='surface factory; all operating wear debited before orbital procurement',
        exclusions='No certified carrier or flight. Partial-year stowage bounded by oldest shelf age, no reuse on failure. Shared spare operating hours only. Separate orbital delivery of xenon remains uncontracted.')
