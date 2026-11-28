"""Museum pick labels for service hardware and the two-axis leaves."""
def service_function(name):
    families=[
        (('Bonded perimeter sleeve',),'Picks up the perimeter tube around its full circumference and feeds load into both lattice chords.'),
        (('Splayed rail strut','Tapered lattice chord','Lattice diagonal','Pierced triangular node gusset'),'Carries tool reactions between the two rail lines and the perimeter sleeve. The joint changes depth along the taper.'),
        (('Rail shoe riser','Carriage running rail'),'Seats the bogie on the perimeter truss so its wheels bypass the foil.'),
        (('Catenary edge','Cable end crimp'),'Transfers edge tension between the two end gussets. The compensated cord hangs below the straight chord.'),
        (('Tapered outrigger','Capture flange'),'Transfers tether reaction from the capture head to two spaced perimeter saddles.'),
        (('Conical guide','Cable terminal alignment'),'Centers the cable terminal in the flared socket on approach.'),
        (('Latch jaw','Latch pivot','Captive latch pivot','Swaged terminal shoulder'),'Retains the seated cone. The two pivoting jaws bear on its shoulder.'),
        (('Compliant terminal','Tether termination','Detachable terminal','Line swage','Compliant inter-panel'),'Allows angular compliance where a temporary line transfers load across a slot.'),
        (('Bogie through','Rail roller','Roller support','Pocketed carriage','Reverse-load','Keeper roller','Rounded keeper'),'Carries the replaceable process head on two bogies with four rail contacts.'),
        (('Rewind bearing','Winding mandrel','Vacuum recovery drum','Spool end'),'Supports and drives the opposed spools for fresh and recovered material.'),
        (('Slotted stripping','Capture manifold','Five metre pickup','Twin-lip','Pickup head','Pickup stay','Recovery pump','Pump service'),'Collects removed coating along the ten-metre swath and routes it toward the enclosed recovery system.'),
        (('Laser survey','Metrology retroreflector'),'Returns the survey beam to register the perimeter relative to the optical grid.'),
        (('Four quadrant','Sun sensor'),'Measures the direction of sunlight at the edge station.'),
        (('Bonded strain','Shielded gauge'),'Carries strain and pointing measurements from the loaded rail node to the service connector.')]
    return next((fn for starts,fn in families if name.startswith(starts)),name)
def bank_label(code):
    k,positive,half=map(int,code[1:4])
    if k==0:return ('Poleward' if positive else 'Equatorward')+' steering leaf / '+('west' if half else 'east')+' half'
    return ('West' if positive else 'East')+' cross-axis leaf / '+('poleward' if half else 'equatorward')+' half'
