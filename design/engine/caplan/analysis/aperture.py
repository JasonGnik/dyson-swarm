"""Translate sun-normal collecting area to collector-v2 mass sensitivities."""
import ladder as l


def collector_comparison(area):
    path=l.ROOT/'design/swarm/satellite/v2/out/budget.json'
    v2=l.read(path)
    projected=v2['nominal']['PV_projected_m2']
    mass=v2['mass']
    compute=mass['by_subsystem']['Compute and heat rejection']['wet_kg']
    residual=mass['wet_kg']-compute
    return dict(reference='design/swarm/satellite/v2/out/budget.json',source_sha256=l.sha(path),
                projected_aperture_per_v2_m2=projected,wet_v2_kg=mass['wet_kg'],
                removable_compute_and_cooling_kg=compute,residual_before_beamer_kg=residual,
                v2_projected_area_equivalents=area/projected,
                retained_v2_stock_before_replacement_optics_kg=area/projected*residual,
                future_collector_stock_at_010_kg_m2_kg=area*.10,
                scope='Equal projected collecting area and unobstructed visibility. The mass sensitivity retains the v2 bus, wings and propulsion. It excludes replacement beamers, beam cooling and spare stock. V2 electrical efficiency is independent of the future power-link assumptions.')
