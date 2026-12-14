# B · District

## First expansion

| Packaged still at frame 42 | Photographic comparison |
|---|---|
| [![Street before the railway](checks/b/before-street.png)](checks/b/before-street.mp4) | ![Photo 06, wet shopping street](../references/photo-06-wet-crosswalk-avenue.png) |
| [![Looking down at the crossing](checks/b/before-air.png)](checks/b/before-air.mp4) | ![Photo 07, light from large signs](../references/photo-07-scramble-wide.png) |

The extension should read as inhabited for several successive blocks. The hero street should remain recognizable. These two paths test the foreground and crossing. They miss most of the skyline, so I also inspected higher and wider angles.

- **Reflection definition and length.** Bright returns from the stalls extend almost to the camera. The broken blue stripe below the large screen is shorter, and the centre lane has less microcontrast than photo 06. The zebra crossing is legible at height, with darker strips where water sits on bare asphalt.
- **Density, repetition and scale.** The first four storeys carry two or three projecting signs per occupied stack. The road reads through the later blocks but the new facades repeat the same rhythm. Aerial views lose the sense of scale once the narrow vertical signs give way to rows of identical dark windows. Long straight edges on the tops of many blocks and the same penthouse box are obvious from 314 m.
- **Light and air.** In the wide photo the glass and plaza share the screen light. Here the nearest pink screen lights the returns behind it. The office walls at the edges of the picture are nearly black. A blue gap swallows the bottom of the distant street. Little separates nearby and distant roofs. The nearest printed signs have a plausible narrow glow, the main graphic a much more saturated cyan and pink. There is little bloom on the far shop lights.
- **Motion.** Inspected the two 96-frame sequences in order and the full frames at the crossing. [Street](checks/b/before-street.csv) averaged 83.59 luma. The biggest global step was 0.544 at 87 and the largest regional one 68.54 at 19. [Air](checks/b/before-air.csv) averaged 37.25 with a 0.611 step at 92 and 129.32 locally at 95 as the right sign clears the edge. No held frames, whole-view flash, stark pop or obvious light shaft through a solid wall. Thin wires break into dots above the shop lights. Fine reflections swim more than the kerb. No detached, persistent ghost of the outer sign. The absence of traffic at the crossing is especially visible from above.
- **Cost.** The [first expansion](measurements/B1Perf.json) spent 8.37 ms on Lumen reflections out of 18.90 ms per frame. There is room to test more local light and depth. Keep this camera path and material scale while varying the upper architecture and adding the elevated line.

## Corrections to test

Mix set-back glass drums, braces, fins and balcony stacks with the original office types, stagger the roofs and add equipment. Carry occasional signs around the upper floors, let a few windows share a lit floor, add lamps on the cross streets and use a second simplified window treatment near the horizon. Keep blades shorter in service cuts. Check that the raised line leaves the screen visible and gives a useful scale reference.

## Second and third passes

| Before | Revised | After the extra horizon pass |
|---|---|---|
| ![Unvaried roofs](checks/b/before-roof.jpg) | ![First roof pass showing the band behind the buildings](checks/b/roof-pass2.jpg) | ![Layered rooftops](checks/b/roof.jpg) |

Raising the camera to 314 m revealed two defects missed by the fixed clip. The sky projection stopped varying below its elevation clamp, and the ground plane ended in clear view from the adjacent tower. Changed the projection to a smooth function of elevation, extended the ground and added outer podiums and road works. Added two more silhouettes, detail behind the distant windows, fog wisps, and lit upper links at selected elevations. Dropped the height falloff to keep more haze at rooftop level. Repeated the 11-view gallery and added a [second inspection route](checks/b/district.jpg). There is now a visible transition from individual lit rooms to distant outlines. White edge lights still repeat and the far blocks do not have the same detail as those within the works.

| Packaged still | Photographic comparison |
|---|---|
| [![Street](checks/b/street.png)](checks/b/street.mp4) | ![Photo 06](../references/photo-06-wet-crosswalk-avenue.png) |
| [![Looking down between the walls](checks/b/air.png)](checks/b/air.mp4) | ![Photo 07](../references/photo-07-scramble-wide.png) |
| ![Secondary junction](checks/b/crossing.jpg) | ![Photo 07 at road height](../references/photo-07-scramble-wide.png) |
| ![Service lane](checks/b/lane.jpg) | ![Photo 10, vending machine light and density](../references/photo-10-vending-alley.jpg) |

The [platform](checks/b/platform.jpg), 15 m shop canyon and 3.5 m service lane read at different scales. Lanterns and machine faces separate the narrow wet strip from the shop floors, though the photographed alley has more irregular small objects and clearer pools of light. A layer of larger signs, the railway, 24 high-level links and bright rooms now carry the eye beyond the nearest blades. With the lower reflection trace resolution the long sign colours survive. Some of the finer breakup within them is softer. The warm counters and cooler street lights still separate cleanly without a white halo filling the whole street. Bloom is tight on the secondary lanterns and a little stronger on the cold platform fixtures. The unoccupied crossings are still conspicuous.

**Motion check.** Reviewed every frame in sequence in the two grids and checked the outer sign and kerb at full size. The fast local changes track boundaries moving through the frame. No frozen frame, persistent detached outline, full-frame flash, prominent wall leak or sudden loss of the lit street at height. Power lines against bright signs and the small reflection fragments are less steady than the roofs and paint. The smaller reflections soften at distance. No large sign changes design as the camera moves.

| Final captures | Mean luma | Highest global step | Largest regional change |
|---|---:|---:|---:|
| [Street](checks/b/street.csv) | 84.28 | 0.542 at 87 | 69.06 at 19 |
| [Air](checks/b/air.csv) | 46.02 | 0.683 at 49 | 127.88 at 95 |

## Geometry evidence

The editor built 53,211 PCG points in 107 tagged layers under eight pins. They include 120 plots, 2,640 shop bays and 50,451 placements. The [component inventory](measurements/BLayout.json) counted 5,456 blades, 6,739 lintels, 2,036 projecting crests and 56 large murals. These are panel counts. They reuse art and do not represent 14,287 unique designs. The default map and a new bake with 620431 had identical per-mesh counts and SHA-256 digests of the placed transforms, rounded to 0.1 cm and 0.0001 for rotation components and scale. Seed 620432 changed the digest and produced 50,194 placements with the same road-tile and guideway counts. The PCG pass also reported signatures 5f1e82b2, c84cd013 and 5f1e82b2 for the original, neighbouring and restored runs. This last signature includes each instance's custom variant.

**Play and budget.** The existing straight walk toward a shop correctly stopped early on a newly solid rail. Kept that test as a rail check, then went around it and into the wall. [The repeated input check](checks/b/controls.jpg) stopped at Y −4.003 m, passed the rail at X −19.419 m and stopped at the shop at Y −7.213 m. Walk, flight, landing, both rain settings, help and the GPU table were also exercised. [The measured 1080p pass](perf.md) averaged 17.288 ms. One frame crossed 33.33 ms, with 20.876 ms for the slowest centile.

**Gate review · PASS · EXPERIMENT.** The PCG district retains the market, adds detail in other directions, responds to its seed and leaves headroom for life and weather. The edges and shops are scenery, the lighting uses unshadowed pools, and the independent camera can enter solids. The station is visible from the street and drone. The train, foot traffic, moving rain and aerial lanes are the next test of depth and scale.
