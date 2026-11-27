"""Discrete surface cargo/refilling and parking-orbit modular assembly booking."""
from math import ceil, exp, log
from datetime import date,timedelta

def refill(net_t,crew=False,orbit=False):
    dv=9.20 if crew else 4.05 if orbit else 6.30
    dry=120+net_t; ratio=exp(dv/(.00980665*365))
    trapped=.002; vent=.01
    fill=dry*(ratio-1)/(1-vent-ratio*trapped)
    if fill>1600*.98: return dict(feasible=False,required_t=fill)
    stored=0; events=[]; d=0;attempts=0
    events.append([d,'depot launch and checkout',0]);d+=6
    while stored*.98<fill:
        attempts+=1;d+=6
        stored*=.9995**6
        if attempts%8==0:
            events.append([d,'pad scrub; no docking',stored]);continue
        off=min(80*.97,1600-stored)
        if off<.01:raise ArithmeticError('depot full')
        stored+=off;events.append([d,'tanker launch/dock + 1 day occupancy',stored])
    # Allow six days to the recipient, topped up if aging changes delivery at edge.
    d+=6;stored*=.9995**6
    if stored*.98<fill:
        stored=min(1600,stored+77.6);events.append([d,'tanker launch/dock + 1 day occupancy',stored]);d+=6;stored*=.9995**6
    if stored*.98<fill:return dict(feasible=False,required_t=fill,limiter='one depot cap and line losses')
    events.append([d,'recipient launch/dock + 2 days occupancy',stored-fill/.98])
    nt=sum('tanker' in e[1] for e in events)
    return dict(feasible=True,net_t=net_t,crew=crew,dv_kms=dv,loaded_t=fill,vented_t=fill*vent,trapped_t=fill*trapped,
         burnable_t=fill*(1-vent-trapped),max_trapped_at_1600_t=(dry+1600)/ratio-dry,
         fluid_split={'methane':1/4.6,'oxygen':3.6/4.6},recipients=1,depots=1,tankers=nt,launches=nt+2,
         launches_per_landed_t=(nt+2)/net_t,ground_prop_t=(nt+2)*5250,duration_days=d,events=events)

def assemble(stages,landing,departure):
    # Factory-delivered pods on carriers. Fuel supplied independently in 70 t net berthing tankers.
    dry=21.7+landing['stage_dry_t']+sum(s['stage_dry_t'] for s in stages)
    fluids=landing['prop_t']+sum(s['prop_t'] for s in stages)
    hydrogen_pods=sum(s['tank_pairs'] for s in stages if s['kind']=='hydrolox')
    pods=sum(s['tank_pairs'] for s in [landing,*stages])
    # 8 t station + 2 kW cold plant per 12 t pod; rolled radiators and arrays ship separately.
    station=8+.055*hydrogen_pods
    structural=max(ceil((dry+station)/75),ceil(pods/4)) # empty paired tanks fit four in one 8 m × 16 m payload bay
    tankers=ceil(fluids/(70*.985))
    flights=structural+tankers
    epoch=date.fromisoformat(departure)
    events=[];n=0;day=0
    while n<flights:
        for pad in range(2):
            if n==flights:break
            event=len(events)+1
            if event%9==0:
                events.append(dict(day=day+pad,pad=pad+1,type='scrub',dock_days=0));continue
            cargo=n<structural
            events.append(dict(day=day+pad,pad=pad+1,type='dry stage/assembly' if cargo else 'fluid delivery',dock_days=2))
            n+=1
        day+=6
    for e in events:e['date']=(epoch-timedelta(days=day+4-e['day'])).isoformat()
    return dict(launches=flights,dry_launches=structural,propellant_launches=tankers,port_days=day+4,pads=2,berths=2,
              events=events,assembled_LEO_t=stages[-1]['wet_stack_t'],orbital_station_t=station,
              wet_storage_t=fluids,delivery_loss_t=fluids*(1/.985-1),cold_power_kW=2*hydrogen_pods,
              cold_energy_MWh=2*hydrogen_pods*24*day/1000,ground_prop_t=5250*flights,
              imported_manifest_to_LEO_t=dry+station+fluids/.985)
