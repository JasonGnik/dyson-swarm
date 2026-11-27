# Jason, what should we build to move the Solar System?

**Keep the Dyson swarm as the power plant. Use the ring-supported mirror to study stability. No design has cleared the tests for taking all eight planets to Alpha Centauri.**

A Dyson swarm is a fleet of sunlight collectors orbiting the Sun. To move the Solar System, an engine has to send something away. Light gives a gentle shove. A gas jet can push harder, if it can get enough gas off the Sun. The Sun’s gravity then pulls the planets along.

## The three hard parts

1. **Turning sunlight into push.** Mirrors aimed at the Sun can add at most about 1.25 Suns’ worth of brightness at the spot they light. The surface mostly shines brighter and very little gas escapes. Caplan’s modeled engine counted on half the incoming energy lifting gas.
2. **Keeping the station up.** Caplan’s station is balanced between two giant jets. In the project simulation, if the return jet cuts out and the main jet keeps firing, the station hits the Sun in about six minutes. Our orbiting-tug variant has a safer shutdown in a simple model. Keeping it fed and operating is a separate problem.
3. **Keeping the planets and comets in place.** Neptune follows the Sun under gravity. A strong or poorly aimed push can stretch Neptune’s orbit. Distant comets are easier to shake loose. All three mirror examples below are above the strongest push tested as gentle for the modeled comet cloud.

[Project simulation](../../design/sim/SIM_EXPLAINED.md)

## Three mirror designs worth comparing

| Design | Time to cross 4.37 light-years and brake, with a fixed target |
|---|---:|
| **Corrected parabolic mirror.** Published by Caplan, with a correction by Svoronos and Caplan. A curved mirror directs the light to get more push. It still needs a way to stay in place, reverse thrust and preserve planetary sunlight. | 18.6 million years at ideal thrust |
| **Ring-supported mirror.** Published by Colin McInnes. A heavy rim helps keep an ideal mirror centered. A mirror aimed along today’s Alpha Centauri line would block direct sunlight to Earth for about one fifth of each orbit in a simple geometry. | 35.8 million years in the middle case |
| **Project Shkadov version.** Our adaptation of a published mirror engine. It still needs workable support, aiming and illumination control. | 27.2 million years at modeled thrust |

Our middle ring-mirror estimate moves the system about **0.0068 light-years in the first million years** of steady one-way push. A separate orbit calculation found Neptune stayed within the project’s eccentricity limit for this particular push-and-brake profile. Alpha Centauri moves, and its current speed toward us alone is about **22 km/s**, compared with the mirror benchmark’s top speed of **73 m/s**. Comet retention and meeting the moving target remain open. [Technical comparison](ALTERNATIVES.md)

## Could we push harder?

**Orbiting gravity tugs are our variant of published ideas.** In the shutdown model, a disabled tug keeps circling the Sun. The middle thrust case crosses the benchmark distance and brakes in **11 million years**, conditional on supplying and directing huge amounts of gas. If all the tugs turn the same way, their exhaust could carry away about **23 times the Sun’s present spin in a million years**. The fleet needs a way to balance that out. A swarm-powered directional laser is a simpler way to test a gentle push using light.

**Give every planet the same shove is our proposed configuration, building on published Earth-sail towing.** In the ideal math it removes the direct pull that would stretch Neptune’s orbit. It still needs a solar engine, a way to deliver power and push each planet, and a plan for the comets. [Tug and planet-assist study](N_new/NEW_DESIGNS.md)

## Would it be easier to move Earth or send ships?

**Move Earth.** Korycansky, Laughlin and Adams propose repeated asteroid flybys to give Earth a wider orbit around the Sun. That could help as the Sun brightens. The Sun and planets exchange momentum internally, so the flybys give the system as a whole zero push. [Original paper](https://arxiv.org/pdf/astro-ph/0102126)

**Send probes or ships.** Parkin’s published sail model gives about **22 years** to fly past Alpha Centauri. Heller and Hippke model about **95 years** to Alpha Centauri A/B with braking by starlight and gravity, using an extremely light sail. Our illustrative large ship takes **437 years** of cruise and still needs braking and life support. Sending a payload and moving the Solar System are different goals. [Flyby model](https://arxiv.org/pdf/1805.01306) · [Braking model](https://arxiv.org/abs/1701.08803) · [Ship comparison](P_bounds/BOUNDS.md)
