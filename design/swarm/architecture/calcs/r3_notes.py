"""Render Round 3 tables from the release, preserving the complete Round 2 narratives."""
from r2_io import HERE, L, YEAR, read
from math import sqrt
from r3_engine import export
import numpy as np


def get(k):return read(HERE/'out'/f'{k}.json')

def table(header,rows):
    return '\n'.join(['| '+' | '.join(header)+' |','|'+'|'.join('---' for _ in header)+'|']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])

def f(x):return f'{x:.4g}'

def prepend(name,body):
    dest=HERE/'notes'/name;stored=HERE/'round2'/name
    if not stored.exists():stored.write_bytes(dest.read_bytes())
    dest.write_text(body.strip()+'\n\n---\n\n'+stored.read_text())

def notes():
    c=get('capture_calendar');d=get('dense_reference');v=get('dense_reference_current_cap')
    orbit=get('reference_orbits');eng=get('engine_interface');plan=eng['v2_withdrawn_planning_option'];r=eng['v3_optional_research_link']
    local=r['local_enclosed_optical_injection_trade'];e=c['selected_service_economics'];p=c['peak']['reference']
    mass=d['installed_generator_kg']/d['pairs']
    linkrows=[]
    for case in plan['options']:
        for opt in case['cases']:
            years=opt['earliest_reference_capacity_equivalent']
            linkrows.append([f(case['eta_electrical_to_basal']),opt['case'],f(opt['dedicated_generators']),f(opt['simultaneous_links']),
                f(opt['captured_fraction_Lsun']),f(opt['head_mass_kg']),f(opt['TX_only_fraction_Mercury']),
                f(opt['TX_plus_generators_fraction_Mercury']),years['unconstrained_economically_positive']['year'] or '—'])
    engine=f"""# Engine interface, Round 3

The passive mirror cap takes its propulsion power directly from the Sun. Keep the operating swarm-to-engine allocation at **0 W**. The large Alfvén-wave proposal has no operating date in either reference column. One optional science article would collect {r['annual_incident_kWh']/1000:.2f} MWh of light in a Julian year if every southern pass were served. The existing industrial generator has no optical head. Even a separately purchased BEAM package misses the direct-link requirement by orders of magnitude. [Engine decisions v2 and v3](../../../v3_STATUS.md) · [Machine-readable interface](../out/engine_interface.json)

## Withdrawn v2 planning option

The historical boundary was 2.1 × 10²³ W of wave power *injected at the base*, with platforms at 2–10 solar radii in the northern 5–30° annulus. Taking the budget literally gives **4.20 × 10²³ W electrical** for coupling 0.5 and **1.591 × 10²⁹ W electrical** for 1.32 × 10⁻⁶. The latter is already 416 solar luminosities at the antenna bus. The source's 4.1 × 10²³ W planning example used rounded inputs. At 30% receiver conversion the optical inputs are 1.40 × 10²⁴ and 5.303 × 10²⁹ W. The receiver conversion heat alone is 9.80 × 10²³ and 3.712 × 10²⁹ W. The json also gives cold-side heat if every watt uses R3a article hardware.

{table(['Electrical → basal','Optical propagation case','Industrial generators','Simultaneous heads','PV sunlight / L☉','Transmitter kg','TX / Mercury mass','TX + generators / Mercury mass','Unbounded positive-flow inventory year'],linkrows)}

The quoted stellar shares count light incident on generating PV. With the localized generator’s trim vanes also intercepted, the 85% propagation cases require {plan['options'][0]['cases'][1]['PV_and_trim_interception_fraction_Lsun']:.4g} and {plan['options'][1]['cases'][1]['PV_and_trim_interception_fraction_Lsun']:.4g} L☉ of total exposed sunlight. All rows assume empty compute bays, {r['heads_per_generator_electrical_ceiling']} sources per regulated generator, 20.83 kW DC and 8.50 kW exiting each 5 m pupil. The 1064 nm *optical* route sizes these rows. Microwave transmission at 5.8 GHz has roughly 48,600 times the diffraction angle at equal apertures and cannot feed this optical receiver without a replacement front end. The current-grade and localized generator masses are separate in JSON. Transmitter masses include the cabinet, 5.4 m envelope, mechanisms, power electronics, coolant, radiators and brackets. Multiple packages require new deck and radiator support. No allowance for those structures, receiver platforms, raw mining, spare parts, or losses in relay craft appears in the mass floor.

An ideal pupil needs a circular receiver {plan['required_ideal_85pct_receiver_diameter_m']/1000:.1f} km across per footprint for the 85% column. The article's own face is only {r['equivalent_receiver_diameter_m']:.2f} m across. At 11 kW/m² the bright face area in the two high-power options is {plan['options'][0]['illuminated_area_at_article_flux_m2']:.3g} and {plan['options'][1]['illuminated_area_at_article_flux_m2']:.3g} m². The first already exceeds the whole spherical 5–30° north annulus at 6 R☉ by a factor of {plan['options'][0]['receiver_field_fraction_of_6R_north_annulus']:.2f}. Placing additional receivers behind the first surface changes shadowing and the accessible flux-tube footprint.

The engine calculation needs {plan['open_flux_required_to_favorable_area']:.0f} times its favorable open-flux area. R3a predicts only 3.95 × 10⁻⁷ optical-to-basal conversion where break-even requires 0.70–1.76%. The modeled actuator gives 5.1 × 10⁻¹⁴ to 1.3 × 10⁻¹³ N per intercepted sunlight watt alongside 2.41 × 10⁻⁹ N/W for the historical photon cap. Northern exhaust would push south. Positive north recoil requires southern exhaust. The R3a single-pass calculation has no verified nonzero lower bound. [Actuator results](../../../engine/alfven_antenna/out/results.json) · [Engine review](../../../engine/alfven_antenna/REPORT.md)

For 0.5 coupling and assumed 85% extended interception the bounded calendar never supplies the generator inventory. Removing land and ore limits gives year {plan['options'][0]['cases'][1]['earliest_reference_capacity_equivalent']['unconstrained_economically_positive']['year']} for generator-equivalent inventory in the positive-flow case and {plan['options'][0]['cases'][1]['earliest_reference_capacity_equivalent']['unconstrained_earliest_including_negative']['year']} with energy-negative rapid growth. Both schedules build compute customers. Neither funds conversion to an optical field. For the R3a coupling even perfect propagation exceeds the luminosity budget. [Annual calendar and definitions](../out/capture_calendar.json)

## Optional southern-pass article

Use the 0.65 AU industrial source lane and a shaded lateral receiver on the 82° article orbit at 6 R☉. At quadrature the path is {r['distance_AU']:.4f} AU, the line of sight is {r['incidence_to_sun_direction_at_receiver_deg']:.1f}° from the Sun on the receiver sky, and the solar angular radius is {r['photosphere_angular_radius_deg']:.2f}°. In the representative 160° colatitude geometry the entire line stays at least 20° off-axis. Across the southern window a choice of four equatorial sectors keeps the path outside the double cone throughout. The orbit itself comes within 8° of the pole. This link stays inside the 0.688 AU cap shell. The geometric one-pole duty of {r['duty_ceiling']:.5f} gives {r['average_incident_W']/1000:.2f} kW orbit average. The corresponding bus energy is {r['annual_bus_kWh']/1000:.2f} MWh/yr. Occlusions, interruptions and hardware failures reduce that ceiling.

For a circular pupil and small, centered receiver the ideal captured fraction is bounded by AₜAᵣ/(λR)² = {r['ideal_pupil_capture_upper']:.3g}. The equivalent diffraction first-null radius is {r['first_dark_radius_m']/1000:.1f} km. BEAM's 0.1-receiver-radius centroid convention would mean {r['centroid_geometry_rad']:.2g} rad here. It is an aperture-registration convention, with no flight demonstration at this scale. The power bound already assumes perfect centering. One full eight-head host supplies at most {1000*r['single_host_incident_ceiling_W']:.3f} mW. Reaching 176.98 kW would need at least **{r['ideal_minimum_simultaneous_heads']:,} simultaneous heads**, {r['ideal_minimum_generators']:,} industrial generators and {r['minimum_source_mass_kg']:.3g} kg in source packages. That takes at least {r['minimum_annual_source_electric_kWh']:.3g} kWh/yr before coverage reserves. The nominal 2 mm·mrad industrial beam-quality case lowers capture to {r['core_small_disk_BPP_sensitivity']:.2g} in the spot-width sensitivity. The commercial 1074 ± 6 nm band misses 1064 nm. A matched replacement has no qualification. JPL's flown 22 cm, 4 W DSOC instrument establishes a communications precedent. [BEAM source budget](../../beaming/out/beaming.json) · [IPG cabinet datasheet](https://cdn.ipgphotonics.com/4be8a158-00db-4fa5-ae1a-b01f00ee3212/IPG_YLS-U-ECO_DS_EN_LTR.pdf) · [JPL DSOC](https://www.jpl.nasa.gov/press-kits/psyche/dsoc/)

## Receiver and shield

The 16.09 m² face delivers 53.09 kW DC and produces 123.88 kW of conversion heat at full beam. R3a budgets 151.44 kW of total cold heat, 416.75 m² of radiator and 335,319 m² of shield for the entire electrode article. Its 27,019 t mass includes a 20 km spine and collectors. The nominal bare fluxes at 2, 6 and 10 R☉ are {', '.join(f'{x/1e6:.3g}' for x in r['bare_solar_flux_at_2_6_10_Rsun_W_m2'])} MW/m². Treat the separately requested 4–100 MW/m² as an environmental stress envelope. For one radiating face, solar absorptance 0.16 and emissivity 0.85, T = (αF/εσ)¹ᐟ⁴.

{table(['Incident MW/m²','Shield equilibrium K','Solar W on exposed receiver','Allowed leak / incident, at 50 W/m²'],[[f(x['incident_W_m2']/1e6),f(x['shield_equilibrium_K']),f(x['full_receiver_unshaded_incident_solar_W']),f(x['maximum_cold_leak_fraction_for_50W_m2'])] for x in r['receiver_shield_cases']])}

At the high endpoint, keeping the front at 1800 K would require effective absorptance ≤0.0051 at the same emissivity, before conduction and internal heat. R3a's passive face reaches 4268 K in the stated stress. There is no demonstrated full-band survival. A receiver needs measured spectral rejection, cold-side leakage, radiator sky view and a qualified peak-temperature duration. Parker's carbon-composite thermal protection provides a real shield precedent for a different flux and area. [R3a hardware bill](../../../engine/alfven_antenna/out/results.json) · [NASA Parker thermal protection](https://www.nasa.gov/solar-system/traveling-to-the-sun-why-wont-parker-solar-probe-melt/)

If the science question accepts locally generated test light, an **enclosed lateral injection fixture** avoids the lane loss. With an assumed 75% enclosed throughput, {local['independent_BEAM_packages']} BEAM-equivalent packages occupy {local['packages_mass_kg']/1000:.2f} t and draw {local['source_on_input_W']/1e3:.1f} kW. Four generator-bus equivalents would need protected illumination and cooling. The separate source/transport heat is {local['source_and_transport_heat_W']/1e3:.1f} kW, requiring {local['source_only_extra_radiator_m2_at_300K']:.0f} m² at 300 K if that entire load uses a 50 W/m² environment and ε = 0.9. Source power is {local['source_electric_kWh_yr']/1000:.1f} MWh/year. The geometry provides an 8 m enclosed trial path on the off-axis host. Source spectrum, generator heat rejection, optical crosstalk and shield life remain open. This alternative changes the electrical supply boundary and has zero flight-service credit.
"""
    (HERE/'notes/engine_interface.md').write_text(engine)
    summary=table(['Calendar year','Qualified today (R2) · L☉ fraction / live pairs / W compute, factory, engine','Reference · L☉ fraction / live pairs / mean W compute, factory, engine','Mercury local available mean W'],[
        [a['year'],'0 / 0 / 0, 0, 0',f"{f(a['reference']['first_sunlight_fraction_Lsun'])} / {f(a['reference']['live_elements'])} / {f(a['reference']['compute_mean_W'])}, 0, 0",f(a['reference']['local_factory_available_mean_capacity_W'])] for a in c['samples']])
    dense_table=table(['Cap finish','First photospheric share ± 1σ','Generator/load pairs','Installed Mercury masses','Along-track pitch m','Δ north thrust, N ± 1σ','Earth SW / IR over bare Sun'],[[label,f"{f(x['first_photospheric_fraction'])} ± {f(x['first_photospheric_se'])}",f(x['pairs']),f(x['installed_mass_fraction_Mercury']),f(x['physical_along_track_pitch_m']),f"+{f(x['delta_north_N'])} ± {f(x['delta_se_N'])}",f"{f(x['earth_mixed_shortwave'])} / {f(x['earth_mixed_longwave'])}"] for label,x in [('Requested interface v3',d),('Parent V11 2 mrad',v)]])
    ranks=table(['Supply','Requested doubling yr','Delivered GWh / life','Payback after dispatch yr','Imported regional kg / initial kW','Life net incl. factory GWh','Concurrent net GWh per annual start'],[[a['supply'],a['doubling_request_yr'],f(a['lifetime_compute_GWh']),f(a['positive_from_dispatch_service_only_yr']),f(a['first_fill_imported_kg_per_peak_kW']),f(a['lifetime_net_including_factory_GWh']),f(a['growing_flow_GWh_per_current_start'])] for a in c['energy_and_growth_trades']])
    end=c['reference_end_state_dates'];sec=d['first_sunlight_Sankey_W']
    report=f"""# Swarm architecture and engine interface, Round 3

Mercury's bounded reference industry peaks at **{p['live_elements']/1e6:.2f} million operating generator–compute pairs in {c['peak']['year']}**. They intercept {p['first_sunlight_fraction_Lsun']:.3g} of the Sun and deliver {p['compute_mean_W']/1e12:.2f} TW at nearby compute rails. No spacecraft or factory in this chain is commissioned. A separate two-band design can collect one tenth of the Sun in the model. It needs tens of quintillions of pairs, enough to change Earth's heat budget. The passive engine needs no swarm power. The proposed coronal experiment remains an optional research load. [Annual data](../out/capture_calendar.json) · [Engine option and experiment](engine_interface.md)

## Capture and delivered power versus time

{summary}

Counts denote live accepted pair-equivalents after transit, retirement and replacement. The calendar starts from a separately purchased 100,000 t regional district at the start of 2150, with a separate port. The reference column uses {c['selected_requested_doubling_yr']} years per requested early doubling, a {c['bounded_district_count_ceiling']}-district ceiling and the owner's accessible ore cap. The first customer arrives in {c['first_active_year']}. The named compute meter includes cohort age, buyer duty and maintenance. Annual mean surface factory capacity is local generation. The first operating district's actual calculated factory work averages {c['first_district_surface_work_mean_W']/1e6:.1f} MW. The architecture delivers zero beamed electricity to either planet, the Moon, or the engine throughout. At the bounded peak the sparse 0.65 AU lane is optically dilute. Its Poisson overlap correction is below 10⁻¹² relative. This calendar concerns the factory-led chain. The separate R2 Earth-built pilot retains its conditional 15.63 GWh over 20 years and 2.49-year payback at compute rails. [Mercury annual histories](../../mercury/out/reference_history.json) · [R2 pilot](../round2/architecture.json)

Lunar Phase 2 and Phase 3 require {c['moon_phases']['phase_2']['local_process_on_W']/1e6:.2f} and {c['moon_phases']['phase_3']['local_process_on_W']/1e6:.2f} MW while producing. They generate their own electricity. The proposed L2 bulk receipts are {c['moon_phases']['phase_2']['L2_freight_trial_kg_yr']/1000:.1f} and {c['moon_phases']['phase_3']['L2_freight_trial_kg_yr']/1000:.1f} t/year under the lunar owner's conditions. Neither phase has a dated deployment or a commissioned onward route to Mercury. [Lunar phases](../../moon/out/moon.json)

### Useful energy and industrial alternatives

{ranks}

The regional commissioning case returns {e['lifetime_delivered_GWh']:.2f} GWh to compute for {e['lifetime_cost_GWh']:.2f} GWh of allocated acquisition, freight and replacements. Local supply of precision parts is an assumption. The still Earth-designated first-fill parts alone weigh {c['earth_freight_stress']['initial_COL_earth_designated_kg']:.2f} kg and add {c['earth_freight_stress']['initial_only_R2_delivery_GWh']:.2f} GWh at the R2 freight boundary. Thus even a positive regional result depends on proving a new supplier. The separate calendar-flow column charges for today's construction while older cohorts produce power. Rapid doubling can produce a positive individual service life and negative annual fleet flow. [Mercury design and freight stress](../../mercury/notes/design.md)

## Reference end state at 0.1 L☉

{dense_table}

Count a packet once if its first swarm interception is photospheric light landing on active PV. The denominator is the Sun's intrinsic luminosity. Cap thermal light, recurrent hits, non-generating trim vanes, and the compute radiators have their own interaction histories. The requested finish gives {d['bare_geometric_fraction']:.4f} unique first-pass capture with the cap removed at the same density. Its unshadowed PV angular area sums to {d['bare_unshadowed_area_sum_fraction']:.4f}. End-state mass includes the {mass:,.2f} kg localized generator and 1,096.36 kg host on every orbit. Mining, replacements, district mass, transfer stages and the cap itself add to it. [Geometry and first-light ledger](../out/dense_reference.json) · [Parent's updated finish](../out/dense_reference_current_cap.json)

{table(['Band AU','Distinct circular rings','Pairs per ring at edges','Total pairs','100-fragment maximum mixed residence'],[[str(x['band_AU']),f"{x['radial_rings']:,}",'–'.join(f(y) for y in x['inner_outer_elements_per_ring']),f(x['occupied_slots']),f"{x['max_fragment_residence_s_for_branching_below_one']/86400:.2f} days"] for x in d['bands']])}

One inclination plane per radius, independent nodes and phases, prograde 0–12°. The distribution sin i = sin(12°)√(1−U²) yields a uniform time-averaged density in sin(latitude). The Sun-normal collector flies with its 63 m wide trimmed axis across track, 28 m rack dimension along track and a nominal 12 m swept radial envelope. Radial pitch is 16 m. Failed attitude control can expose the full span. The 0.688 AU mirror shell, both 5° cones and Earth's radial excursion remain free of operational satellites. Delivery paths through the equatorial gap would require separate time slots, braking and acceptance. The third-band trade at 1.82–2.18 AU took 9.05 × 10¹⁹ pairs. Rotating the long axis across track let the two nearer bands meet the same target with fewer pairs and no asteroid-belt plant.

For each radial cell use τ = A ln(r₂/r₁)/(2 pᵣ pₛ). The probabilistic model traces finite-disk light from the photosphere, reflections, thermal emission and multiple contacts until escape. Optical depth includes tilted control vanes and tangential compute radiators. Earth estimates include inward as well as outward crossings at 1 AU and project onto a spherical absorber. Sixteen shell samples and two million independent test packets give the quoted sampling errors. The two cap finishes are tuned independently. Assumptions include uncorrelated slot phases, gray surfaces, 45° vane tips and symmetric PV thermal emission. Discrete shadows, gravity-driven correlations and aged coatings would change the result.

The nominal northward thrust including collectors is {d['mixed_north_N']:.3g} N for interface v3 and {v['mixed_north_N']:.3g} N for V11. The signed difference is measured against the corresponding bare-cap realization. Moving the outward heat fraction from 0.3 to 0.7 gives v3 increments {d['thermal_direction_sensitivities'][0]['delta_N']:+.3g} and {d['thermal_direction_sensitivities'][1]['delta_N']:+.3g} N. Photospheric illumination at Earth changes by {d['earth_direct_delta']:+.3f} times bare solar flux, while full-spectrum illumination changes by {d['earth_all_delta']:+.3f}. For shortwave albedo 0.3 and unit longwave absorption the mixed absorbed budget is {d['earth_mixed_absorbed_relative_to_bare_SW_albedo_0p3']:.3f} times the bare reference. An old L1 shade sized for cap-only direct light cannot be credited with removing diffuse belt radiation. [V3 and V11 status](../../../v3_STATUS.md) · [Source constants](https://arxiv.org/abs/1510.07674)

The nominal radial surface gap is 4 m. Independent Gaussian radial errors would each have to stay near or below {d['one_expected_inward_tail_per_day_year_sigma_per_asset_m']:.3f} m even in a screen allowing one expected adjacent-pair exceedance per year at one independent sample per day. Real correlated outages invalidate that tail model. In the simplified particle-in-a-box test the conditional branching number is 100(1−exp(−nσvt)), σ = 625 m² and v = 0.2 times local circular speed. Loss of one body can persist much longer than the residence limits above. Three independent three-year REBOUND runs per representative radius, with eight planets and SRP, give a maximum sampled ideal-track plus 1% residual-SRP demand of {max(x['planet_plus_1pct_SRP_peak_m_s_yr'] for x in orbit['trajectories']):.2f} m/s/yr. The owner allocates {orbit['owner_20yr_available_dv_m_s']:.2f} m/s over 20 years. An uncontrolled full-shadow differential consumes half the nominal 4 m gap in {min(x['seconds_to_consume_half_4m_nominal_gap_from_rest'] for x in orbit['trajectories'])/60:.1f} minutes in the fastest sample. Dense flight lacks an accepted failure-recovery or replenishment strategy. [Trajectory results](../out/reference_orbits.json) · [JPL orbit elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL mass parameters](https://ssd.jpl.nasa.gov/astro_par.html)

### Inventory years and optical reach

{table(['Unbounded regional year','Nominal 0.65 AU isolated target','Live pairs','Same count spread over v3 two bands','Processed ore / Mercury mass'],[[x['year'],f(x['owner_nominal_target']),f(x['live_pairs']),f(x['outside_cap_same_count_Lsun']),f(x['raw_ore_mass_Mercuries'])] for x in c['unbounded_sensitivities']])}

MERC's owner series assumes isolated generators at 0.65 AU. Distributing its same inventory across the selected exterior rings gives less power per pair. Extending the final unconstrained production rate to the required pair count gives **{end['v3_cap']['energy_positive_unconstrained']['year']}** for v3 and **{end['contemporary_cap']['energy_positive_unconstrained']['year']}** for V11. Both are arithmetic inventory sensitivities beyond the published history. The bounded regional case never reaches either design. The rapidly growing energy-negative case advances the v3 inventory year to {end['v3_cap']['fastest_energy_negative_unconstrained']['year']}. These comparisons assume fully supplied factories and unlimited area, without charging additional outer-lane delivery or higher-precision traffic control.

## Engine interface

The dedicated option book gives both antenna efficiencies, generator and transmitter inventory, Mercury fractions, propagation aperture, conditional inventory dates, laboratory alternative and shield stress. The approved engine allocation is 0 W. The proposed science port is 176.98 kW optical on southern passes. [Engine interface calculations and sources](engine_interface.md) · [Interface JSON](../out/engine_interface.json)

## Reproduction

From the swarm directory, run the project interpreter with `-B` on `architecture/calcs/r3_dense.py`, `r3_orbits.py`, `r3_release.py`, `r3_notes.py` and `r3_verify.py` in that order. The release joins the current owner products; the accepted Round 2 analysis is preserved under `architecture/round2/`. [Checks](../out/checks.json)
"""
    prepend('design.md',report)
    phase=e['lifetime_delivered_GWh']*1e9/(20*(YEAR/3600)*e['named_peak_kW']*1e3)
    cad=f"""# Round 3 architecture drawing and power-flow handoff

Draw two populated equatorial bands around a closed northern photon cap. The dense image is a conditional reference design, with a dated sparse Mercury industrial sequence in an inset. The interplanetary electricity service has zero installed transmitters. [Authoritative geometry and powers](../out/dense_reference.json) · [Interface option](../out/engine_interface.json)

## Hero view and scales

In the physical model set 1 AU = 1 model unit and keep the v3 cap at 0.688 AU, colatitudes 0–75°, 82.64% occupied. Draw 0.87–0.94 and 1.08–1.32 AU bands extending ±12° from the cap's equatorial plane. Use 12 representative traces per band. Their thickness is symbolic. The Earth–Moon system is at 1 AU in the gap and Mercury's industrial source assets are at 0.65 AU in a separate historical layer. The solar radius is 0.0046505 AU. Show a 5° axial outline through the closed cap as a reserved volume. Draw a dashed optical research connection from the 0.65 AU lane to the southern 6 R☉ article and a separate thin historic northern proposal. Use distinct legend entries for installed wired routes, optical tests and surface freight. Keep Moon/Mercury/Earth remote beaming links dashed and annotate 0 W. Two alternative panels should carry the v3 and V11 metrics below.

{dense_table}

Use an orthographic pole-oblique hero and a meridian cutaway at equal AU scale. Solar and cap radii remain at 1×. Show the Moon orbit at 15× its separation in a separate Earth inset; do not translate that exaggeration into Earth–Sun geometry. For a 2.64 AU-wide drawing rendered at 2400 px, use a 6 px generator glyph. A 63 m vehicle then has about 1.57 × 10⁷ graphical magnification. Show no literal strings or rigid structures between free-flying rings. Show solar and beam paths on different layers.

## Exploded and cutaway views

Explode the bands along the cap axis for the count view, with a scale-break mark and their true radii repeated. Ring labels are {d['bands'][0]['radial_rings']:,} and {d['bands'][1]['radial_rings']:,}. A true-scale local inset uses metres, with 16 m between orbit radii, {d['physical_along_track_pitch_m']:.2f} m along track for v3 and {v['physical_along_track_pitch_m']:.2f} m for V11. Place x cross-track, y along-track and z toward the Sun. Show a full-swept outline at loss of attitude. Use the true 28 m along-track rack extent and the ±6 m nominal control envelope.

Instance COL's single localized generator and compute host per occupied position. Its four 6.25 × 25 m Si wings total 625 m². Show two 13 × 6 m processor leaves edge-on to the Sun, eight 3 m square Al vane foils on tip rails at x = ±29.5 m and y = ±3.2/±9.8 m, and two Mg propulsion pods at z = ±5 m. Draw one 1.6 × 1.4 × 0.95 m hub, four 3.40 × 1.70 × 1.70 m shipping rack envelopes per regional localized pair in the delivery inset, and inset the 4 m electrical host feeder. Label {mass:,.2f} kg generator plus 1,096.36 kg host. Link the per-SKU count, material, mass and dimensions in the exploded drawing BOM. Layer ornaments and lane boundaries carry zero material mass. [COL generator parts and localized bill](../../collector/out/industrial_generator.json) · [COL exact part placement](../../collector/notes/cad_spec.md) · [Reference shipping](../../mercury/out/mercury.json)

The southern test article sits at 0.02790 AU. Use a separate 6 R☉ inset with 1 R☉ per scale bar and an additional metre-scale cutaway. Draw the 20 km spine, two 3 km contact radii, refractory shield, off-Sun 16.09 m² active receiver, 416.75 m² radiator, cold side and its incoming optical port. One BEAM budget coupon shows the 250 kg 0.430 × 0.808 × 0.900 m laser cabinet, 195 kg 5.4 × 5.4 × 2.2 m passive assembly, 58 kg metrology, 32 kg conversion, 40 kg coolant skid, nine 2 × 2 m panels totaling 108 kg, and 23 kg brackets/harness. Use the exact component materials and envelopes in the linked BOM. Source hardware totals 706 kg per optional package, zero per selected compute pair. [Optical package dimensions](../out/engine_interface.json) · [Complete R3a article hardware](../../../engine/alfven_antenna/REPORT.md)

## Sankey source data

This panel represents the first unique PV sunlight in the 10% v3 scenario. Use watts internally. Widths at each split sum to the upstream width. The receiver optics, vanes, cap IR and recurrent scattered light have separate boundaries. The regulator and rack calculations include secondary heating. Only the first primary share is allocated to the plotted useful power.

{table(['Edge','Online W'],[[k,f(sec[k])] for k in ['photospheric_first_W','reflected_SW_W','absorbed_W','PV_heat_and_curtailment_W','dispatched_cell_W','generation_distribution_loss_W','regulated_bus_W','hotel_feeder_conversion_W','compute_online_W','beams_W','orbital_factories_W','engine_W','Earth_W','compute_final_heat_W']])}

Split sunlight into reflected and absorbed. Split absorbed into PV heat/curtailment and cell electricity, then split each electrical boundary into losses and its downstream meter. Return compute power to heat as a final serial edge. Zero-width remote allocations get text labels. A buyer-duty and aging sensitivity applies the sparse MERC lifetime factor {phase:.4f} to online useful watts, yielding {sec['compute_online_W']*phase:.4g} W at compute. Additional curtailment moves to waste heat. This simple dispatch transfer does not qualify dense service. Show the physically bounded peak in a separate panel with {p['compute_mean_W']:.4g} W at the compute meter, local factory generation drawn from its own source, and zero remote beams. [Machine-readable edges](../out/dense_reference.json) · [Dated operating points](../out/capture_calendar.json)
"""
    prepend('cad_spec.md',cad)

if __name__=='__main__':notes()
