**No, Jason.** At full push, **81.06%** of the swarm’s collected sunlight powers the polar lasers, **18.80%** goes to planet control, and **0.14%** goes to comet shepherds. That leaves **0% separately budgeted for computing**. After conversion losses, **59.44%** of the collected power actually leaves the polar lasers as light. [Power accounting](/workspace/dyson-swarm/design/sim/live/README.md)

The [live simulation](/workspace/dyson-swarm/web/sim/index.html) now opens with six guided scenes. Each has one sentence, a camera move, and labels pointing to the action. The guide runs the v2 Sun-and-eight-planet integration at a fixed rate, with engineering details in a closed drawer.

| Scene | Story sentence |
|---|---|
| [1 · Sunlight](/workspace/dyson-swarm/design/sim/live/screens/story_1.png) | Millions upon millions of collectors circle the Sun, catching sunlight on their broad panels. |
| [2 · Power beams](/workspace/dyson-swarm/design/sim/live/screens/story_2.png) | At full push, the swarm spends 81.06% of the sunlight it collects on beams aimed at the Sun’s north pole. |
| [3 · Exhaust](/workspace/dyson-swarm/design/sim/live/screens/story_3.png) | The beams heat a patch of the Sun, and hot gas shoots out like exhaust from a rocket. |
| [4 · The push](/workspace/dyson-swarm/design/sim/live/screens/story_4.png) | As gas shoots out one way, it pushes the Sun along the dotted path the other way. |
| [5 · Planet orbits](/workspace/dyson-swarm/design/sim/live/screens/story_5.png) | The Sun’s gravity holds the planets in orbit while small powered helpers push each planet along and keep its orbit on track. |
| [6 · Comets](/workspace/dyson-swarm/design/sim/live/screens/story_6.png) | Far beyond the planets, small craft give comets gentle nudges to keep them from falling toward the Sun. |

The [end card](/workspace/dyson-swarm/design/sim/live/screens/story_end.png) gives the trip time in one sentence: **4.37 light-years in 1.19 million years, including braking**. **Explore freely** opens the free camera.

**24 tests passed**, including all retained physics checks. Chromium reported zero console, page, or request errors. I inspected all seven 1920×1080 desktop captures and the [412×844 mobile capture](/workspace/dyson-swarm/design/sim/live/screens/story_mobile.png). [Test results](/workspace/dyson-swarm/design/sim/live/TESTS.md) · [Visual review](/workspace/dyson-swarm/design/sim/live/STORY_REVIEW.md)

**Open issue:** The comet deflection is illustrative. Actual comet coverage and real-world planetary force transfer remain unverified.