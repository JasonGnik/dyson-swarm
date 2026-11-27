"""Common-destination counterfactual. No delivery between lane customers is included."""
import csv
import math
from review import OUT,load,csvout,p

def main():
    rows=list(csv.DictReader((OUT/'integer_manifest.csv').open()))
    ref=load('mercury/out/mercury.json')['reference']['customer_energy']['regional']
    blk=load('massdriver/out/blk1_service.json')['constrained_operation']
    count=blk['attempts_per_nonempty_service_age_yr']
    from review import manifest
    _,limits=manifest(load('mercury/out/mercury.json')['reference'])
    cap,tare=limits['drum_net_cap_kg'],limits['per_drum_tare_budget_kg']
    z=math.expm1(13/24)
    result=[]
    for row,old in zip(rows,ref['manifest_by_service_age'],strict=True):
        left=count
        while left:
            for qty in range(min(left,4),0,-1):
                racks=qty*int(row['racks'])
                if racks>p['cargo']['rack_count_first']:
                    continue
                packing=qty*float(row['empty_rack_kg'])
                bare=qty*float(row['product_kg'])+packing+float(row['indivisible_stage_kg'])
                drums=math.ceil(z*bare/(cap-z*tare))
                dry=bare+drums*tare
                mg=z*dry
                if drums<=4 and dry+mg<=float(rows[0]['gross_kg'])+1e-6:
                    break
            else:
                raise ValueError('No feasible packed departure')
            result.append(dict(age_yr=row['age_yr'],customers=qty,racks=racks,drums=drums,gross_kg=dry+mg,
                         old_reference_kg=qty*old['surface_departure_cargo_kg'],mg_kg=mg))
            left-=qty
    csvout('common_destination_batches.csv',result)
    assert sum(x['customers'] for x in result)==4*count
    print(len(result),sum(x['gross_kg'] for x in result)/1000)
if __name__=='__main__':
    main()
