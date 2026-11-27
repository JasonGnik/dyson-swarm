"""Power and material flows, with proportional ribbons and separate accounting boundaries."""
from collections import defaultdict
from style import *
from project_bom import sourced_parts
from data import check

def power_flow(d):
    g,op=d.g,d.op
    sun=g['P_sun_intercepted_W']
    p=Plate('ENERGY BALANCE','Where the sunlight goes',
      'The silicon wings power an attached computer. Separate reflector vanes use sunlight to steer the vehicle.',
      'Sources  ·  COL industrial_generator.json and wireless_host.json  /  BEAM beaming.json  ·  Steady-state model. Main figure percentages use incident sunlight.')
    p.text(54,212,'SOLAR WINGS',17,TEAL,mono=True)
    p.text(474,212,'FIRST CONVERSION',17,TEAL,mono=True)
    p.text(986,212,'ELECTRICAL DELIVERY',17,TEAL,mono=True)
    h=332; x1,x2=218,451; y=285; factor=h/sun
    p.text(54,347,'Wing sunlight',25,bold=True)
    p.text(54,390,power(sun),33,AMBER,bold=True)
    p.text(54,428,'100% incident',21,DIM)
    p.rect(x1-6,y,6,h,AMBER)
    outputs=[('Heat from the wings',d.heat,268,'#d59d75'),('Reflected light',d.reflected,562,BLUE),
             ('Electricity taken',d.electric,677,TEAL)]
    for name,value,entry,col in outputs:
        height=factor*value
        p.ribbon(x1,y,x2,entry,height,col,.55)
        p.rect(x2,entry,7,height,col)
        mid = entry+height/2
        p.text(479,mid-13,name,25,bold=True)
        p.text(479,mid+19,f'{power(value)}   ·   {100*value/sun:.2f}%',22,col)
        y+=height
    # Continue the electric branch at its original scale, including small real losses.
    start=677
    for name,val,entry,col in [('Generator losses',d.gen_loss,315,AMBER),
                             ('Rack wiring, converters & controls',d.host_loss,417,PINK),
                             ('Compute electronics',d.meter,551,TEAL)]:
        height=val*factor
        p.ribbon(729,start,960,entry,height,col,.88);p.rect(958,entry,7,height,col);start+=height
        p.text(987,entry-12,name,23,bold=True)
        p.text(987,entry+21,f'{power(val)}   ·   {100*val/sun:.2f}%',22,col)
    p.line([(729,690),(766,690),(960,665)],MUT,1.1,'--')
    p.text(987,653,'Beam to remote users',23,bold=True)
    p.text(987,682,f'{power(g["P_beamed_W"])}   ·   {100*g["P_beamed_W"]/sun:g}%    /    no transmitter fitted',20,MUT)
    w=d.inputs.get('collector/out/wireless_host.json')
    if w:
        trial=max((r for r in w['scenarios'] if r['successful']),key=lambda row:row['gap_m'])
        p.line([(54,731),(1386,731)],GRID)
        p.text(54,756,'OPTIONAL OPTICAL TEST   /   SHADED DATA LOGGER',15,TEAL,mono=True)
        p.text(54,793,f'{w["source_DC_W"]:.2f} W input   /   {w["P_beamed_W"]:.2f} W emitted   /   {1000*trial["net_rail_W"]:.3f} mW available for a {1000*trial["logger_load_W"]:.2f} mW logger at {trial["gap_m"]:g} m',24,bold=True)
        p.text(1386,792,f'{100*trial["net_rail_W"]/w["source_DC_W"]:.3f}% of test input',21,DIM,ha='right')
    else:
        p.text(54,795,'Ribbon width measures watts. Heat includes infrared exchanged with the rack. Compute electricity ultimately leaves as heat.',19,DIM)
    p.compare(f'{power(g["firm_commissioned_load_W"])} at the customer meter',f'{power(d.meter)} to compute · {power(g["additional_solar_incident_on_trim_W"])} separately incident on vanes')
    p.save('diagram_power_flow')

def material_groups(stock):
    if stock in ('Al','Mg','iron','Ti','steel'):return 'Metals'
    if stock in ('Si','silicon','glass','aluminosilicate','oxide'):return 'Silicon, glass & oxides'
    if stock in ('film_finish','coating','epoxy','PI'):return 'Films & finishes'
    return 'Devices & composites'

def material_flow(d):
    local=d.local
    columns=[['Mercury','Earth'],['Metals','Silicon, glass & oxides','Films & finishes','Devices & composites'],
             ['Power electronics','Wing blankets','Frame & repair','Flight & steering'],['One generator']]
    subs={'PV cassette':'Wing blankets','flight services':'Flight & steering','generator PMAD':'Power electronics',
          'repair':'Frame & repair','structure':'Frame & repair','metal propulsion':'Flight & steering','photon control':'Flight & steering'}
    edges=[defaultdict(float) for _ in range(3)]
    for row,earth_kg,mercury_kg in sourced_parts(d):
        part=subs[row['subsystem']]
        for origin,stock,value in [('Earth',row['import_stock'],earth_kg),('Mercury',row['local_stock'],mercury_kg)]:
            if not value:continue
            family=material_groups(stock)
            edges[0][origin,family]+=value;edges[1][family,part]+=value;edges[2][part,'One generator']+=value
    for level in edges:
        check(sum(level.values()),local['mass_kg'],'kg')
    ledger='BOM bom.json and COL industrial_localization.json' if d.bom else 'COL industrial_localization.json'

    p=Plate('MATERIAL BALANCE','Making more of each generator on Mercury',
        'The localized design replaces imported precision hardware with heavier local alternatives. Each ribbon measures installed mass.',
        f'Sources  ·  {ledger}  /  MERC mercury.json  /  MOON moon.json. Sourcing is assumed.')
    xs=[54,405,817,1218];widths=[172,241,216,167]
    for x,name in zip(xs,['SUPPLIER','MATERIAL FAMILY','PARTS & ASSEMBLIES','FLIGHT UNIT']):
        p.text(x,218,name,17,TEAL,mono=True)
    totals=[defaultdict(float) for _ in columns]
    for index,e in enumerate(edges):
        for (a,b),v in e.items():
            totals[index][a]+=v
            if index==2:totals[index+1][b]+=v
    scale=247/local['mass_kg']
    locations=[]
    for i,col in enumerate(columns):
        heights=[max(68,totals[i][k]*scale) for k in col]
        offset=462-(sum(heights)+15*(len(col)-1))/2
        pos={}
        for k,h in zip(col,heights):
            pos[k]=offset+(h-totals[i][k]*scale)/2
            offset+=h+15
        locations.append(pos)
    colors=[[TEAL,BLUE],[AMBER,TEAL,BLUE,PINK],[AMBER,TEAL,BLUE,PINK],[TEAL]]
    for i,e in enumerate(edges):
        source=dict(locations[i]); dest=dict(locations[i+1])
        for a in columns[i]:
            for b in columns[i+1]:
                v=e.get((a,b),0)
                if not v: continue
                h=v*scale
                p.ribbon(xs[i]+widths[i],source[a],xs[i+1],dest[b],h,colors[i][columns[i].index(a)],.44)
                source[a]+=h;dest[b]+=h
    for i,col in enumerate(columns):
        for j,k in enumerate(col):
            x,w=xs[i],widths[i];h=totals[i][k]*scale;mid=locations[i][k]+h/2
            p.rect(x,mid-max(64,h)/2,w,max(64,h),PANEL)
            p.rect(x,mid-h/2,4,h,colors[i][j])
            p.text(x+12,mid-12,k,21,INK,bold=True)
            p.text(x+12,mid+16,f'{totals[i][k]:,.1f} kg',21,colors[i][j])
    p.line([(54,691),(1386,691)],GRID)
    p.text(54,729,'Current-grade industrial design',24,bold=True)
    p.text(54,773,f'{d.g["mass_kg"]:,.1f} kg wet; {d.g["current_grade_earth_import_kg"]:,.1f} kg bought from Earth.',20,DIM)
    p.text(756,729,'Moon and asteroids',24,bold=True)
    moon_receipts=d.moon_phases['phase_3']['reference_design']['freight']['reference_received_kg_yr']
    p.text(756,773,f'No input to this unit. Separate lunar freight trial: {moon_receipts/1000:,.0f} t/year.',19,DIM)
    p.compare(f'{d.q["live_elements"]} generators commissioned',f'{local["mercury_made_fraction"]:.2%} local mass · {local["earth_import_kg"]:.1f} kg of Earth parts per unit')
    p.save('diagram_material_flow')
