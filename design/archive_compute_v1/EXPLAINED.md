# The Dyson swarm, explained

*A plain-English walkthrough of [DESIGN.md](DESIGN.md). The numbers come from the scripts in `calcs/` and are checked by `evals/`.*

![One collector: a 50 m square of thin film, about 0.7 tonnes](cad/collector_render.png)

## The big idea in one paragraph

The Sun puts out about 20 trillion times more power than humanity uses. Almost all of it flies off into empty space. A Dyson swarm is millions, and eventually more than 10¹⁷, of thin sheets orbiting the Sun. Each sheet catches some of that light and turns it into electricity. There's no solid shell, because a shell would tear itself apart. It's a cloud of independent satellites. Everything we drew up, from collector design to cooling and delivery, follows from three facts. Sunlight is weak per square meter. Space is big. Launching mass is expensive.

## The plan in three steps

1. **Phase 1, 1 TW, built on Earth.** One terawatt is about a third of all the electricity the world uses. We build it on Earth, launch it, and park it near Earth's orbit around the Sun. It powers computers sitting right next to the collectors, and only the answers (data) get sent home.
2. **Phase 2, 1% of the Sun, built at Mercury.** Launching from Earth can't scale that far, so we land a small robot factory on Mercury that builds more factories. Those factories make the collectors and fling them into orbit.
3. **Phase 3, most of the Sun.** This stays on paper. Our numbers show it needs better technology and more raw material than Mercury has. That's an honest finding, not a gap we hid.

**Bottom line:** Phase 1 works on paper but needs about 200× today's global launch rate. Phases 2 and 3 hit four measured walls (see §06, §08, §09). Those walls are now the interesting engineering problems.

## 01 Mission: why park near Earth first?

- **What:** a cloud of about 6.5 million collectors trailing Earth in its orbit around the Sun.
- **Why this way:** Mercury's orbit gets about 7× stronger sunlight, but it's so far from Earth that beaming the power home loses most of it. Starting near Earth keeps everything short and simple.
- **How big:** the total collecting area is about 16,200 km², a bit bigger than Connecticut.
- **How we know:** sunlight at Earth's distance is 1,361 watts per square meter, a measured value. Area times sunlight times efficiency has to equal the power we claim, and an eval rechecks that from scratch.

## 02 The collector: a kite made of foil

- **What:** a 50 m square of plastic film (polyimide) with a thin aluminum layer. Solar cells cover 30% of it, and the rest is mirror strips. Light booms stretch it flat like a kite frame. Four small "sails" at the edges steer it.
- **How big:** it weighs 725 kg, about half a small car. Spread over the 2,500 m² sheet, that's 0.29 kg per square meter, roughly 3–4 sheets of printer paper.
- **Output:** 176 kW at Earth's distance, enough for about 150 average US homes.
- **How it steers:** sunlight pushes on things. On the whole sheet, that push is about 0.019 N, the weight of two paperclips. Tilting the edge sails turns the sheet, the way a sailboat uses wind. Japan's IKAROS solar sail tested this in space in 2010.
- **Honest weak spot:** only about 5% of the sunlight hitting the sheet comes out as usable power after aging. That's because cells cover just 30% of it, they degrade, and it runs warm. A better collector is the single biggest lever in the whole design.

## 03 Thermal: everything in space is a heater

- **What:** anything that catches sunlight and doesn't turn it into electricity gets hot, and the only way to shed heat in space is to glow it away as infrared. That's the Stefan–Boltzmann law: radiated power rises with temperature to the fourth power.
- **Numbers:** the sheet sits around 280 K (about 7 °C) near Earth and about 384 K (111 °C) at 0.55 AU. Every watt the computers use ends up as heat, so 1 TW of compute needs about 1,070 km² of radiator panels. That's a bit smaller than the city of Los Angeles, and it weighs more than the collectors.
- **How we know:** the eval recomputes each temperature from absorbed power = emitted power.

## 04 Power: send answers, not energy

- **What:** we compared three options. A laser to the ground from Mercury's distance delivers only about 14% of the power. Microwaves from near Earth deliver about 52%. Wiring the collectors straight into nearby computers delivers 97%.
- **Why:** beams spread out. Physics sets a minimum spot size, about wavelength × distance ÷ aperture. Over 100 million km, even a perfect laser makes a spot kilometers wide. Data is cheap to send, so we move bits instead of watts.
- **Delay:** a message takes up to about 17 minutes to reach Earth.

## 05 Materials: Mercury is a metal-rich rock

- **What:** NASA's MESSENGER probe measured Mercury's surface: silicon, magnesium, aluminum, calcium, sulfur and a little iron. Our collector is mostly aluminum (72%) and silicon, so the ingredients are there.
- **Why Mercury:** strong sunlight, no air, weak gravity. Leaving Mercury takes 4.25 km/s, about 9 MJ per kg, roughly the energy in a quarter liter of gasoline.
- **Honest finding:** a 99% swarm of today's thick collectors would use about 92× the rock in Mercury's mantle. Switching to ultra-thin 6 g/m² mirror film (about 1/13 the weight of printer paper) cuts the collector mass, but over a 50-year build with 98% recycling, the radiators needed to dump the waste heat push it back up to about 236 Mercury mantles. **Full capture doesn't close with any material we modeled.**

## 06 Factories that build factories

- **What:** we send a 100-ton "seed" factory, about the weight of 2–3 loaded semi-trucks. It uses local rock to build copies of itself, plus collectors.
- **Why:** it's compound interest. *In the idealized comparison*, if factories double every 1.4 years, 50 doublings turn 100 tons into about 10²⁰ kg, which is the scale Phase 2 needs.
- **The catch, and it's the big one:** the seed only has 0.3 MW, about what 250 homes use. Mercury's surface sunlight can't feed swarm-scale factories, so we redesigned it: the factory builds power satellites in a 500 km orbit that beam power down. But a satellite at that height sees the ground station only about 10% of the time, and only about 1.5% of the power actually arrives. In our model each power satellite pays back less energy than it took to build and launch it, so the loop shrinks instead of compounding. The compound interest never gets going.
- **What would fix it:** do the heavy industry in orbit, right next to the collectors, instead of on the ground, and build machines that can make about 99% of themselves from rock. Nobody can do that today. It's the hardest problem in the project.

## 07 Getting the pieces where they go

- **Earth to Mercury:** the 100 t seed takes about 42 heavy-rocket launches, then roughly 11 years riding solar-electric "ion" tugs, the same kind of engine as ESA's BepiColombo probe on its way to Mercury.
- **Off Mercury:** an electric railgun-style "mass driver" on the ground flings 100 kg packets into orbit with no rocket fuel. Each shot takes about 3.8 GJ, the energy in about 100 liters of gasoline, delivered as electricity.
- **Phase 1's real bottleneck:** about 11.7 million tons of hardware means about 234,000 Starship-class launches, or about 137 per day for almost five years. The whole world currently does a few hundred launches a year.

## 08 Running the swarm: millions of satellites, no crashes

- **What:** collectors fly in rings with lanes and a 250 m keep-out bubble around each one, like air-traffic control. Sunlight pressure is only about 0.4% of the Sun's pull on these sheets, but that's enough for the edge sails to make small, steady corrections.
- **Honest finding:** with that spacing and lane layout in the chosen 1%-wide band, there's only room for about 1/141 of the collectors Phase 2 needs. Packing them tighter takes much better navigation, or formation flying.
- **Debris:** one smash makes fragments that can hit others, so disposal and spacing rules are part of the design. A 2025 paper (Lacki) studies exactly this risk. Even a one-in-a-billion yearly failure rate leaves hundreds of millions of dead units at Phase 2 scale.

## 09 Putting it all together

- **Phase 1 is physically fine but logistically huge.** It's about 11.7 million tons of hardware, roughly 234,000 Starship-class launches. Even at 50,000 launches a year (about 137 a day), it takes 4.7 years, which overruns the 4-year window the parts' lifetime allows. The world does a few hundred launches a year today.
- **Energy payback:** about 5 months (~149 days) of output repays the energy used to build and launch Phase 1.
- **Cost:** about $1.8 trillion if launch and solar get very cheap, up to about $200 trillion at today's prices. The world economy is about $110 trillion a year.
- **Phase 2 and 3 have no honest date.** The blockers are named and measured: factory power at Mercury, safe spacing, launch energy for replacements, and the mass of waste-heat radiators.
- **So what's real now:** the collector, its attitude control, its cooling, and the Phase 1 cluster are designable and testable today. That's what the next phase simulates ([NEXT_PHASE.md](NEXT_PHASE.md)).

## How do we know any of this is right?

Every number comes from a script you can rerun (`cd calcs && ../.venv-dyson/bin/python run_all.py`). A separate eval suite (`evals/run_evals.py`) recomputes the physics independently, checks that every subsystem uses the same shared numbers (`params.yaml`), and compares against published values. An independent AI reviewer then attacks the design like a hostile NASA review board, and we fixed what it found (`evals/ITERATIONS.md`).

## What you need to decide

The real choices that only you can make are listed in [DESIGN.md → Decisions for Jason](DESIGN.md#decisions-for-jason). The short version: what the power is for (AI compute in space or electricity on Earth), how futuristic the technology is allowed to be, what the first real milestone is, which Mercury wall to attack first, and whether this becomes a public project, a Kardashev Clock tie-in, or an agent loop.
