# A · Retail street

**What to check.** Enter the market through a human-scale strip of reflected light. From above the same frontages should remain attached to a convincing upper city. These checks use the two four-second moves in [PLAN](PLAN.md). Motion comes from the camera, ripple normals, changing window occupancy and display electronics at this gate. Vehicles, people and falling water belong to C.

## First pass

| Game at frame 42 | Photographic comparison |
|---|---|
| [![First pass looking along the street](checks/a/before-street.png)](checks/a/before-street.mp4) | ![Photo 06, avenue](../references/photo-06-wet-crosswalk-avenue.png) |
| [![First pass looking down at the street](checks/a/before-air.png)](checks/a/before-air.mp4) | ![Photo 07, wide urban crossing](../references/photo-07-scramble-wide.png) |

Click a game frame for its 24 fps clip. The wide photo is useful for relative light output of screens and spill on pavement. Its near-horizontal angle limits the comparison with the downward view.

- **Length and definition of reflections.** The near lane has a slick surface, but the bright spots under the signs are soft and poorly connected. Photo 06 has distinct broken streaks across the paint. The centre line runs through a dark, empty strip.
- **Sign density and scale.** Several blades per shop cover the first few floors well. They all stop along the same roof line. There is no larger scale of advertising at the next junction. Stools, kerbs, overhead wires and the bicycle put the doors in scale. Two food counters in a row use the same outline.
- **Haze and lighting.** Light disappears too quickly after the market. Behind it the road ends against blue-black glass. There are almost no pools left in the aerial angle. Laneways and suspended cables seem detached when their supports disappear into the dark.
- **Bloom and saturation.** The lanterns approach white, losing their ribs. Printed faces on the fascias clip toward a uniform cream. The aqua sign reflections need to carry more colour onto the road. There is room for more light in the air between lamps.
- **Temporal check.** Read all 96 frames in each clip, including the fast left-edge parallax. [Street trace](checks/a/before-street.csv) averages 79.4 on a 0–255 luma scale. The largest adjacent mean change was 0.51 at frame 87. A passing pole and facade at frame 93 account for the largest local change, 85.39. [Air trace](checks/a/before-air.csv) averages 18.88 with peak mean change 0.225 at frame 6. The largest regional change, 49.47, was at frame 1. No held frame, whole-scene flash or conspicuous long afterimage. Fine rail and letter edges shimmer in motion. Some of the thin span wires vanish between supports. The main light loss tracks distance from the street.
- **Cost.** The first presented 1080p run at 58% TSR spent 2.25 ms on average in Lumen reflections and 1.60 ms in TSR. Frame time averaged 10.40 ms, with 17.22 ms for the slowest 1%. The spare time justifies trying full-resolution reflection tracing, a higher input resolution, a finer fog grid and more persistent pools.

## Changes to test

Move the strongest form of light into the background over the crossing. Vary the size and mounting of signs with three tube silhouettes, a bowed strand of lamps, layered menus, an animated projection and product screens. Change the occupants on the hero frontage. Lower lantern output, texture the surface of the pavement, introduce a zebra crossing and give warm and cold light more distance to overlap. Preserve the same cameras, FOV, exposure method and deterministic playback cadence.

## Recheck · m-a

| Packaged game at frame 42 | Photographic comparison |
|---|---|
| [![Market crossing](checks/a/street.png)](checks/a/street.mp4) | ![Photo 06](../references/photo-06-wet-crosswalk-avenue.png) |
| [![Display canyon](checks/a/air.png)](checks/a/air.mp4) | ![Photo 07](../references/photo-07-scramble-wide.png) |
| ![Close passage](checks/a/passage.jpg) | ![Photo 09](../references/photo-09-lantern-alley.png) |

The first gallery uncovered an SM6 shader fallback in the mural. Corrected the identifier and made shader fallback a build failure. The second gallery showed toy-like food rows, unlabelled stock, a high stool base and the same serving counter facing itself in the narrow lane. Added printed cartons, irregular settings, lacquer grain, grounded bases, foliage in pots, weighted cloth signs, debris in the gutter and a different mix of shops and pools down this lane. The local light from the machine and the amber paper are now distinguishable.

The central display now reads down the street and lights the crossing through haze. Lamp ribs hold colour. Puddle edges have patches of both distinct and broken lettering, with a much longer return on the right. The lane still lacks some of the fine, bright noise across the wet aggregate in the photo. At this camera height the paint is foreshortened. The signal, kerbs and cones establish scale. Upper signs now stretch above the repeated balcony units. Aerial luma is roughly double the initial view, with broad near-field colour on the glass. Glass farther up the shaft is still dark and the flat roofs repeat. Saturation is strongest in the central cyan and pink panel, with pale shops and dark gaps controlling the average. Brighter LED faces bloom less widely than the brightest screens in photo 07. The middle of the crossing and the far roadway are still quiet. There is no train or crowd yet.

**Frame review.** Checked the 96 frames in each move on both GI variants, then examined the final High captures at full resolution. No repeated frames, obvious exposure snap, unmotivated flash through a wall or large pop-in. The near rim sign changes position quickly as the camera passes. Letter edges get soft against the dark grille, and fine cables break up at distance. No long, detached duplicate contour stood out. Reflection detail is less stable than the source signs as it crosses small rough patches.

| High capture | Mean luma | Largest mean step | Largest 40 × 40 regional change on a 640 × 360 sample |
|---|---:|---:|---:|
| [Street](checks/a/street.csv) | 84.43 | 0.505 at 87 | 69.00 at 19, near the outside of the frame |
| [Air](checks/a/air.csv) | 38.27 | 0.609 at 92 | 129.22 at 95, white emblem moving out on the right |

**Play and budget.** The [input sheet](checks/a/controls.jpg) covers the guide, forward walk, rain endpoints, flight, landing, GPU display and shop contact. Key events sent through PlayerController moved the pawn from X −24.00 m to −21.41 m. Flight reached Z 15.44 m. The next Tab settled on the road at Z 0.90 m capsule centre. Moving left stopped at Y −6.24 m on the kerb side. The [F1 capture](checks/a/stats.jpg) shows per-pass timings in the graphics and compute queues. This diagnostic shot used the lighter gather setting. A clean settings file was restored before the final High path captures. See the [comparison measurements](perf.md).

**Gate review · PASS · EXPERIMENT.** The fixed route establishes the warm retail spine and much brighter high-level landmarks, with only one full market block required here. The visual tradeoff remains adjustable. Keep the retail scale and road treatment for the district. Address the repeating tower sections, dark mid-distance and the view under the bridge in the next build. For this stage the amount of rain controls atmospheric density. Particle input and the two film controls are reserved for C and D.
