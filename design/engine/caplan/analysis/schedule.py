"""Minimum-time history at the adopted commissioning and cruise acceleration limits."""
from math import expm1, sqrt
import ladder as l

CAP = 2e-14
START = 1.8e-14
COMMISSION = 5*l.MYR


def profile(peak=CAP,start=START):
    v0=start*COMMISSION
    x0=v0*COMMISSION/2
    vmax=sqrt(peak*(l.D-x0)+v0*v0/2)
    turn=COMMISSION+(vmax-v0)/peak
    return [[0.,start],[COMMISSION,peak],[turn,-peak],[turn+vmax/peak,0.]]


def mass_ratio(time, events, k, b):
    # d(M/M0)/dt=-k|a|/CAP*(M/M0)-k*b from natural background loss.
    ratio=1.
    for (start,acc),(stop,_) in zip(events,events[1:]):
        dt=max(0.,min(time,stop)-start)
        level=abs(acc)/CAP
        ratio+=(ratio+b/level)*expm1(-k*level*dt)
    return ratio


def mission(force, q0, sysmass):
    """Regulate force and escaping flow to the instantaneous system inertia."""
    m=l.mission(force,q0,sysmass)
    events=profile()
    time=events[-1][0]
    turn=events[2][0]
    natural=l.L/l.C**2+l.ref.WIND
    k=q0/sysmass
    b=natural/q0
    departed=sysmass*(1-mass_ratio(time,events,k,b))
    spent=departed-natural*time
    del m['variable_mass_turn_s'],m['frozen_rate_variable_mass_Myr']
    m.update(arrival_s=time,turn_s=turn,clock_Myr=time/l.MYR,peak_m_s=(time-turn)*CAP,
             acceleration_events_SI=events,reference_peak_force_N=force,
             actual_departure_force_N=force*START/CAP,ramp_s=0.,
             mission_loss_kg=spent,solar_loss_fraction=spent/l.M,
             end_inertial_mass_kg=sysmass-departed,natural_loss_kg=natural*time,
             mass_decay_k_s=k,background_b=b,effective_full_rate_seconds=spent/q0,
             optimality='Minimum time for the two adopted acceleration ceilings and immediate reversal. Global optimum over directions, exposure limits and actual populations is unknown.',
             basis='Straight polar displacement with braking. Flow and power ratings at cruise acceleration and departure mass. Mass feedback includes background radiation and natural wind.')
    return m
