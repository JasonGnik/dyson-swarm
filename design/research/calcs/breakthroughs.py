"""Closed-form stellar-engine budgets. SI throughout. Run with python3 -B.
No file I/O, orbit integration, downloaded constants, or external dependencies.
"""
from math import asinh, cos, log1p, pi, radians, sqrt, tanh

C = 299792458.0
G = 6.67430e-11
GM = 1.3271244e20
M = GM / G
R = 6.957e8
L = 3.828e26
AU = 149597870700.0
YR = 365.25 * 86400
MYR = 1e6 * YR
D = 4.37 * C * YR
BIND = GM / R
W = sqrt(2 * BIND)
MU0 = 1.25663706e-6
SIGMA = 5.670374419e-8
EARTH = 5.9722e24
WIND = 1.32e9
HE_ENERGY = 5.85e13


def clock(force):
    return 2 * sqrt(M * D / force)


def row(name, force, escape=0):
    time = clock(force)
    print(f'{name:26s} F={force:.5g} a={force/M:.5g} T_Myr={time/MYR:.5g}'
          f' escape_kg/s={escape:.5g} spent/M={escape*time/M:.5g}')


def fueled_force(rest_flow, kinetic):
    # p c = sqrt(K(K+2mc^2)). With rates this gives thrust.
    return sqrt((kinetic/C)**2 + 2 * rest_flow * kinetic)


def mid_bisect(target, values, lo, hi):
    # First value of values(parameter) is the expended mass, monotone increasing.
    for _ in range(100):
        mid = (lo + hi) / 2
        if values(mid)[0] < target:
            lo = mid
        else:
            hi = mid
    return values((lo + hi) / 2)


def stock_trip(power, stock):
    """Supplied mass, zero lift cost. s = endpoint thrust / photon thrust."""
    photon_time = clock(power/C)

    def budgets(s):
        time = photon_time / sqrt((2*s + 1/s**2)/3)
        mass = time * power/(2*C**2) * (s - 1)**2 * (s + 2)/(3*s)
        return mass, time, 2*s*C/(s**2 + 1)

    return mid_bisect(stock, budgets, 1, 1e7)


def lifted_stock_trip(power, stock):
    """Maximize weighted thrust subject to binding, rest mass and power.
    Exact jet kinematics, Newtonian well and fixed vehicle mass. In the centre
    use photons. Integrals are analytic over normalized half-leg time.
    """
    k = 1 - BIND/C**2
    w = sqrt(2*BIND - (BIND/C)**2)
    qmax = k*power/w**2
    fastest = clock(power/w)
    if stock >= qmax*fastest:
        return qmax*fastest, fastest, qmax

    def primitive(x):
        return x*sqrt(1+x*x) - asinh(x)

    def budgets(z):
        edge = w/(C*k*z)
        mass_rate = power/w**2 * (k*(1-edge) - (asinh(z)-asinh(z*edge))/z)
        weighted = (power/C*edge**2/2 +
                    power/w*(primitive(z)-primitive(z*edge))/(2*z*z))
        time = sqrt(2*M*D/weighted)
        return mass_rate*time, time, power/w**2*(k-1/sqrt(1+z*z))

    return mid_bisect(stock, budgets, w/(C*k), 1e7)


def main():
    print(f'M={M:.8g} D={D:.8g} b={BIND:.6g} w={W:.6g} m/s')
    for years in (1e5, 1e6, 1e7, 47e6):
        time = years*YR
        a = 4*D/time**2
        peak = 2*D/time
        print(f'T={years:g} yr a={a:.4g} F={M*a:.4g} peak={peak:.4g} m/s'
              f' abs_impulse={2*M*peak:.4g} peak_KE={M*peak**2/2:.4g} J')

    print('Cold surface feed: terminal km/s, clocks in Myr for 1%, 10%, 100% useful L')
    for u in (1e5, 3e5, W, 1.2e6, 1e7):
        unit_flow = L/(BIND + u*u/2)
        print(f'{u/1000:.3f}:', *(f'{clock(f*unit_flow*u)/MYR:.4g}'
                                    for f in (.01, .1, 1)),
              f'q_full={unit_flow:.4g} spent_full/M={unit_flow*clock(unit_flow*u)/M:.4g}')
    for name, coeff in [('photons', 1), ('parabola', .75), ('ring disc limit', .269)]:
        row(name, coeff*L/C)
    row('wind redirect', WIND*4e5)
    row('wind powered 0.1 L', fueled_force(WIND, .1*L), WIND)
    row('wind powered 1 L', fueled_force(WIND, L), WIND)

    stocks = {'main belt': 4.008e-4*EARTH, 'Kuiper': .0197*EARTH, 'Mercury': 3.301e23,
              'Saturn': 5.683e26, 'Jupiter': 1.898e27}
    for name, stock in stocks.items():
        mass, time, speed = stock_trip(.1*L, stock)
        print(f'{name}: stock={mass:.4g} impulse_at_w_per_M={stock*W/M:.4g} m/s'
              f' years_at_1e13={stock/1e13/YR:.4g} opt_Myr={time/MYR:.5g}'
              f' endpoint_u/c={speed/C:.4g}')
        assert abs(mass/stock-1) < 1e-9
    for fraction in (.001, .01, .02):
        mass, time, end_flow = lifted_stock_trip(L, fraction*M)
        print(f'cold L cap {fraction} M: spent={mass/M:.5g} T_Myr={time/MYR:.5g}'
              f' endpoint_q={end_flow:.5g}')
    for eps in (.007, .7438*.007, 1):
        ueff = C*sqrt(eps*(2-eps))
        for fraction in (.001, .01, .1):
            beta = tanh(-.5*ueff/C*log1p(-fraction))
            print(f'impulsive eps={eps:.6g} stock={fraction}: beta={beta:.6g} yr={4.37/beta:.6g}')
        row(f'ideal rate eps={eps:.4g}', L/BIND*ueff, L/BIND)
    gross = .1*L/BIND
    he, hydrogen = gross/4, 3*gross/4
    v = sqrt(2*.25*HE_ENERGY*.75)
    f = he*v
    row('Caplan Eq7 1 L', L/BIND*.004*C, L/BIND)
    row('He return 0.1 L', f, he)
    print(f'He v={v:.5g} return={v/3:.5g} gross={gross:.5g} He={he:.5g}'
          f' Pburn/L={he*HE_ENERGY/L:.5g} Pjets/L={.25*he*HE_ENERGY/L:.5g}'
          f' waste_area_1000K={.75*he*HE_ENERGY/(.9*SIGMA*1000**4):.5g}'
          f' return_K_at_station/L={.5*hydrogen*(v/3)**2/L:.5g}')
    useful = .01*L
    flow = useful/(2*BIND)
    net = flow*W*cos(radians(8))
    row('EM lift 8 degrees', net, flow)
    area = 1e17
    surface_speed = sqrt(2)*W
    print(f'surface speed={surface_speed:.5g} B_pressure={sqrt(2*MU0*flow*surface_speed/area):.5g} T'
          f' B_He_nozzle={sqrt(2*MU0*f/area):.5g} T')
    r = .4*AU
    print(f'tug m for EM={net*r**2/GM:.5g} kg; He={f*r**2/GM:.5g} kg;'
          f' wind_pressure_field={sqrt(2*MU0*WIND*4e5/(4*pi*r**2)):.5g} T')
    print('r in AU: solar g, closed-lobe sufficient constant acceleration for an initially circular test orbit')
    for radius in (1, 30.1, 2000, 1e4, 5e4, 1e5):
        gravity = GM/(radius*AU)**2
        print(f'{radius:g}: {gravity:.5g} {(sqrt(1.5)-1)**2*gravity:.5g}')
    for a in (net/M, f/M, 2e-14, 2.3e-12):
        print(f'a={a:.4g}: saddle_AU={sqrt(GM/a)/AU:.5g} T_Myr={clock(a*M)/MYR:.5g}')
    for x in (.999, .99, .9):
        print(f'M/M0={x} orbit={1/x:.5g} L={x**3.5:.5g} flux={x**5.5:.5g} fuel_timescale={x**-2.5:.5g}')
    print(f'0.1 L at 0.65 AU: aperture={.1*4*pi*(.65*AU)**2:.5g} m2;'
          f' 0.03 L_e at 100 kW={.03*L/1e5:.5g} units;'
          f' wire mass at 961 kg/unit={.03*L/1e5*961:.5g} kg')
    # Limits that exercise both a finite inventory and the full-rate branch.
    assert abs(clock(L/W)/MYR - .730) < .003
    assert abs(lifted_stock_trip(L, .02*M)[1]/clock(L/W) - 1) < 2e-6
    assert abs(f - hydrogen*v/3) < 1e-12*f
    assert abs((W*W/2 + BIND)*flow/useful - 1) < 1e-12


if __name__ == '__main__':
    main()
