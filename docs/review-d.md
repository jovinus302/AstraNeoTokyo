# D · Last Train

## First complete pass

The two checks here use the original camera paths in [PLAN](PLAN.md) in the first build containing the cinematic. The pictures link to the corresponding clips. Photo 07 supplies a comparison for the wet crossing and its large displays. No aerial photograph was provided.

| First pass, frame 42 | Photograph |
|---|---|
| [![Street pass](checks/d/before-street.png)](checks/d/before-street.mp4) | ![Photo 06](../references/photo-06-wet-crosswalk-avenue.png) |
| [![Air pass](checks/d/before-air.png)](checks/d/before-air.mp4) | ![Photo 07](../references/photo-07-scramble-wide.png) |
| ![First film playback, second 14](checks/d/first-counter.jpg) | ![Photo 09](../references/photo-09-lantern-alley.png) |

- **Materials and light.** Light projects down the avenue almost to the bottom edge. Paint retains a diffuse core and smooth dark asphalt reflects colour, but 06 has much finer broken white points. The wet kerb and bollards are bright and clean at ground level. The lamp pools still bloom more than the bright windows in 07. There is enough blue haze to lose individual windows beyond the train, and more red and amber near the cooks than the middle of the street. The pink and green in the nearest blades feel stronger and more uniform than 06.
- **Repetition and scale.** The nearest person appears a little shorter than the hanging lanterns. The semicircular upper shop panels, pole labels and stocked counter help locate the pedestrian strip. There are several signs per bay but two blue-red vertical faces recur in the same view, including a near copy against the billboard. The three visible counters share nearly identical light rigs, kettles and vacant stools. Compared with 09, there are large areas of unmarked surface. The [upper canyon](checks/d/first-climb.jpg) shows nearly identical lit oblongs and too little depth between rooms. In the [last view](checks/d/first-sky.jpg) the grey-purple sky is well exposed but too many roofs share a profile.
- **Motion review.** Inspected all 96 frames of [Street](checks/d/before-street.csv) and all 96 of [Air](checks/d/before-air.csv) in sequence. The largest global steps are 1.917 luma units at 3 and 0.675 at 45. The [largest local steps](checks/d/before-peaks.jpg) are again at 94 and 95, the headlamp pair and bright design on the screen edge. No frozen frames, severe duplicate silhouettes, new broad light leaks or street-wide pop. Individual small reflections on the taxi and fine railings still crawl.
- **Film.** The uninterrupted 60 s shot passed the P test, including the 24.6 s train arrival and two views of airborne traffic on the lift. The first complete [3840 × 2160 MRQ trial](measurements/D1Movie.json) decoded to 1,440 frames with no holds. The largest adjacent mean change is 3.562 levels at frame 429 as a power pole crosses a vending machine. Frames 1033–1038 pass a bright window on the right. The [lantern string at 714–725](checks/d/lanterns.jpg) moves rapidly in front of the railway. The image is continuous but has a staccato edge in that part of the tilt. Inspect modest motion integration here. The 4K encode peaked at 5,404 MiB across the board and the job test including startup took 141 s. Keep a single full-resolution tile, normal texture streaming and game scalability to preserve room for the encoder.

## Repair plan

Seat a few customers and give vendors articulated arms and utensils that land inside the kettles. Distinguish shop identities on the main street while keeping each scene's palette. Compare the same wet-road, stall, high-window and skyline angles. Test the movement of thin highlights, handheld props and passing signs. Repeat both camera checks and measure the final packaged route separately from the movie.

## Street adjustments

| Drizzle at 23 cm | Downpour at 23 cm |
|---|---|
| ![Sparse reflected light](checks/d/film-thin.jpg) | ![Reflections in standing water](checks/d/film-thick.jpg) |

- **Water.** In D8b the two exposures have matching eye, lens, clock and moving traffic. The yellow kerb and the standing cone are fixed. Under drizzle only a few basins reflect the sky and distant signs. Downpour produces continuous long reflections and the stronger haze separates the train from the foreground. Coarse and fine ripple scales run at different frequencies. In the continuous control probe the displayed rate hit 0 with the wet layer still at 0.5186, and 1 with the layer at 0.6976. It finished at 1. Only the atmospheric and drop response is immediate.
- **Pavement.** The [lane paint](checks/d/crossing-rain.jpg) is thinner under the two pairs of wheel tracks. The opening [cast cover](checks/d/manhole.jpg) has catches, bolt heads and a raised wave seal. The old tactile strip ran directly below the bases of the guard posts. Moved the guides clear of them and added a spur and domes at the crossing. Their first weather pass came out almost black around the dimples. Back off the deepest stains.
- **Passing cabs.** [Taxi](checks/d/taxi.jpg) and [side view](checks/d/cab-front.jpg) show the new metal backing filling a hole beside the headlamp. A [48-frame test sampled every fourth frame](checks/d/wipers.jpg) follows the blades up to their stops and back. The first wipe left strong regular concentric bands on the glass. Soften these and vary the spacing. The reflection source for the panes is a blurred projection of six in-game views from this project. The opaque body and the road use Lumen. The transparent glass approximation cannot reproduce a perfectly local reflection of a passing car.

## The last open kitchen

| Beneath the hatch | From the kerb |
|---|---|
| ![Lantern light on the cook, kettle, ladle, hob and food](checks/d/counter.jpg) | ![Frontage seen past a clear umbrella](checks/d/house.jpg) |

At the first kitchen the old blank hatch is now a working counter. [The arm and skimmer](checks/d/ladle.jpg) pivot at the shoulder, elbow, hand and pot. Shoulder-to-hand reach changes during a stir and a brief lift to check the stock. The same local frame places the outlet for the steam. The hand grips the handle at both ends of the stroke. The gas jets and rivets survive the closer lens. [Pigment and wire frames](checks/d/expression.jpg) help the face at 47° and at street distance, although the eyes, neck and shoulders still look sculpted in close-up. 140 stalls have a host. Seated customers have a separate leaning pose and folded umbrella. These people remain scenery.

[Three rows in the blue cabinet](checks/d/stock.jpg) now have different tin and bottle silhouettes, curved wraps, shelf tickets and seals. The lower panel has a [coin slot and contact reader](checks/d/selection.jpg). In the [view past the cases](checks/d/vending-row.jpg), the luminous boxes light the metal wall and the strip of wet brick beside them, closer to photo 10. A packaged check caught a Nanite material fallback that cooking missed. A separate six-triangle pane carries the translucent cover. The denser opaque parts remain on Nanite. The cover samples our own street probe, so reflections will disagree with moving umbrellas if examined very closely.

## Climbing out of the market

Signs on the 24 main frontages now have a deliberately chosen family with different lower blades. The upper canyon has suspended light sculptures. Windows show room depth through perspective projection of floor, ceiling and furniture onto separate layers. The round [observation deck](checks/d/roof-light.jpg) has rear walls and furniture in actual geometry. Moving the lamps inward made the floor divisions visible in the [wide skyline](checks/d/roof.jpg). Low-resolution reflected facades and the distant curtain of silhouettes remain easiest to see above the developed blocks.

| Motion integration | Packaged R |
|---|---|
| ![Frame 715. Three samples and 108 degrees on the left, five samples and 72 degrees on the right](checks/d/shutter.jpg) | ![MRQ monitor with the live camera, frame count, progress and estimate](checks/d/export-preview.jpg) |

One sample makes the wire frame jump during the fastest rotation. Three at 108° smear the horizontal ribs almost flat and leave successive strut edges visible. The five-sample, 72° setting recovers the bands, with a softer, continuous edge against the large screen. Tried both TSR and TAA for the movie. TAA cut the GPU memory increase by about 440 MiB at the same displayed resolution and sample count. The rendering window needed to ignore MRQ's coverage alpha for its preview. Checked the actual monitor after fixing it. At 84 game ticks Esc stopped a partial export, kept the result with the suffix `.mp4.partial`, and returned to the pawn. P started again, stopped and restored control in the same run.

## Shelter and sound

The early cloth tops had a circular white patch directly above the warm fixture. A downward cone cleared the leak but cooled the kitchen. Rotating it inward and opening the inner angle recovered [the cook and the back wall](checks/d/canopy-warmth.jpg) and preserved [the blue fabric seen from above](checks/d/canopy-top.jpg). The comparison on the left is the straight downlight. The right uses the revised lamp.

![Same camera with rain blocking disabled and enabled. Look at the line beneath the top centre bottle and behind the lower green bottle.](checks/d/shelter.jpg)

The first run lets all drops through. The second uses 12 nearby rectangles from the 2,640 baked shop fronts. It removes the spray in front of the shelves. The railway control also lost the splashes in the middle of the crossing while retaining them at the sides. The mask covers the close Niagara streaks and impact crowns. It approximates the canopy as a level rectangle. Projected mist, the water film and the ripples on the paving are still continuous. Individual moving umbrellas do not block particles.

The eight game layers make the kitchen and trains easier to find by ear. In the packaged flight the reported eaves gain fell from .385 at 1.4 m to .001 at 297.4 m while wind rose from .099 to .541. The moving turbine layer rose to .653 at 278.3 m and then fell to .196 over the next 19 m of ascent. These are mixer inputs, not measured loudness.

Tested R using real-time audio. The first test with streamed sound produced an AAC track with audible holes. Keeping the short PCM source library resident closed the gaps. Unreal's MP4 writer requires a synchronous, non-real-time device. During export the game keeps the original device, assigns a second one to this world, then restores the first. Releasing the new mixer in a cancellation callback failed because it tried to drain the same task queue twice. The final release runs in the main loop after the input task. In the ordinary packaged test Esc cancelled at tick 84, the game renamed the partial file, the second device closed, P worked again, and Esc restored the street view and mix. A separate 84-frame run through the lanterns completed. At three points the decoded audio led the original by 17.5 ms, less than half a frame.

## Street paper

| Kitchen lamps, same camera | Above the junction |
|---|---|
| ![Heavy hoops and a wire badge on the left. Inked paper on the right.](checks/d/paper.jpg) | ![Long sleeves and short globes on the cross-street wire](checks/d/strand.jpg) |

The first lamps looked like plastic barrels. Metal rings stayed black even when the paper behind them was overexposed. Added creases to the actual geometry, printed the graphic across the folds and faded the bamboo shadows at distance. The new caps have rolled lips, tacks, cords and ties. A support rod on the counter now takes all four hooks. Each lamp uses one of 16 new painted stencils. The first version of the ivory lamp still looked flat from the junction. Reduced blue and green in its shaded portions and pushed the heat toward the centre.

The [notice board](checks/d/rack-print.jpg) has imperfect pins and corners that stand proud of the paper. There are 64 separate print designs. The [labels](checks/d/circuit.jpg) now wrap the pole, with vent slots and a lock on the side facing traffic. The new fabric and paper catch local light at different angles. From [inside the passage](checks/d/passage.jpg) these small elements help establish a human scale in the cool zones where the large signs aren't in frame.

## Eye line and utensils

The stall is a hard test because the camera can get right up to the ladle. The cooks' arms moved but the faces held a fixed stare and the first diner raised both hands together. Split the near sleeve, cuff and grip and solve the elbow against the chopsticks. The head now follows the pot. Each side of the curved eye has its own lid and the pupils share a gaze direction. Separate commuter heads can turn toward the kerb as their feet settle.

![Close sequence of one cook looking up, blinking and opening his eyes behind the spectacles](checks/d/blink.jpg)

The [20 displayed poses](checks/d/reach.jpg) come from a 156-frame packaged take at 24 Hz with the camera on the other side of the counter. The [solver samples](measurements/D17Table.json) include warm-up. On seat 3 the shoulder-to-wrist distance varied from 21.8 to 30.3 cm. Mouth clearance ranged from 21.2 cm down to contact. Both the stick tip and summed bone-length errors stayed below 1 mm. These are joint targets. The image check still matters for cuff intersections, fingers and noodle length.

![Same stall angle before and after the second sweep of hair](checks/d/turn-head.jpg)

A smooth patch of skin interrupted the swept fringe in the first take. Continuing the crown over the side locks and combing the normals along the strands removed the bare spot from this angle. At this distance the broad locks, lip poses and gloves still look sculpted. The characters read better as moving silhouettes at normal walking distance.

## Counter light

![Unshadowed light, one close light with an 11.7 cm radius, then the broader 23.2 cm setup](checks/d/task-light.jpg)

In the first frame the ladle and the back wall have the same warm value. The first shadow test restored the colour of the metal inside the spoon and gave the under-shelf bottles a much darker silhouette. It also put a hard black notch on the cook's arm. Widening the source keeps the shadow of the other spoon with a softer edge. This wider setting runs on the ten warm stalls along the main street. The other local fixtures remain unshadowed. The new lights fade before 22 metres to keep the [shadow cost](perf.md) low.

![Counter viewed from the curb before and after the lighting adjustment](checks/d/under-counter.jpg)

## Lenses and rain

![Left to right, original, stronger and retuned projector with the new grade](checks/d/approach.jpg)

The old low beams lit the zebra but the glass itself looked like bright trim. Brightening the forward lobe and the projected spot initially hid the grille behind a white cloud. The last version reduces the spot to 712 lumens, the reach to 14.78 m and volumetric scattering to .485. Head-on light blooms, with more shape left in the body behind it. The brightest patches of the crossing still clip at this angle.

![Stop lights on the cab and the left turn, round source at left and broad rear cone at right](checks/d/tail.jpg)

The point lights went through the boot. On the right the stop lamps cast backward onto the asphalt and their glass gets brighter with the same brake command. In a [41-frame check at the lights](checks/d/indicator.jpg) the left amber strip goes dark twice while the lower stop bars stay lit. The sheet samples every third frame from 0 through 33. The opposite side remains steady. Checked the same response on the moving turn at the market zebra. The edges of those bright films can still show a faint previous position.

![Same camera and exposure, original and revised grade in street and roof views](checks/d/contrast.jpg)

The local bright points in photos 05 and 06 sit very close to deep darks. Applied a small increase in contrast and reduced overall saturation. This deepens the blues along the kerb and keeps the roof lights distinct. Also tested [no spray, subtle and stronger diffusion](checks/d/filter-strength.jpg) over the new grade. The stronger filter expands the reflection under the taxi and distracts from the broken rim of the water. Kept the middle setting. A generated mask changes bloom in response to rain. It is stationary on the lens and only affects existing light.

The [early impact shader on the left](checks/d/splatter.jpg) put the same three dots over each small white ring. Near the gutter that looked like a repeated symbol. The revised Niagara particles have independent seeds for bead heights, brightness, timing and the shape of the crown. The lip flattens with viewing angle. The material underneath continues to use two ripple fields. The two simulations are independent, so a crown does not necessarily line up with a particular normal-map wave.

## Interaction and recovery

| Guide | Drag and wheel |
|---|---|
| ![Key labels and actions](checks/d/guide.jpg) | ![Moving the marker and stepping down from 75%](checks/d/drag.jpg) |

Tested the packaged input stack at [1920 × 1080](measurements/D21UI.txt) and [1280 × 720](measurements/D21Compact.txt). The route walks, brackets the rain, flies and lands, toggles GPU statistics, meets a stanchion and reaches a shop wall through the gap. A press outside the track did not drag when passing over it. A drag from one quarter of the track crossed the midpoint and stopped at 75%. The wheel dropped it to 70%. Escape closed the panel and hid the cursor. The test supplies virtual viewport coordinates and uses the player's normal button events. It does not move the system pointer.

In the [recovery test](measurements/D21Retry.txt) the first R was cancelled during output. R in the same process wrote a fresh MP4 without replacing the 5,103,276-byte partial file. The new file held all 69 requested 4K pictures and [stereo audio](measurements/D21Retry-sound.json). P still started and stopped afterwards. The original real-time device and the walker's view returned after both exports.

## Through the traffic lanes

![Rear quarter and flight deck at the same instant, original, first glass and revised glass](checks/d/shuttle.jpg)

At 5.29 s the commuter shuttle was a near-black box from above. The new pressure vents, split rings and roof marker separate it from the buildings. In the middle the reflections made the wet glass look frosted. The version on the right reduces the distortion, brings the instrument light onto the suits and lets the reflection build up at the edge of the glass. The two panoramas come from the project's own street and upper lane with moving objects disabled. They approximate the sky behind the camera. They cannot show an adjoining shuttle.

The [top, bus, underside and delivery service views](checks/d/lift-modules.jpg) show the retained light sockets, new lift fittings and two different load bays. The bus keeps a flat image of riders on the side. The pilot and dash are modelled. A low pass through the lane still reveals the difference. The [58-batch flight](measurements/D23Bench.json) cost 23.613 ms with 0.498 ms attributed to translucency before tuning the glass. One of 1,905 measured frames took over 33.3 ms.

## Pulling focus

![The old f/5.6 fixed focus on the left and the new opening on the right](checks/d/rack-focus.jpg)

The opening originally left the only detailed object in the foreground out of focus. The first half-second now follows the ironwork from 57 to 49 cm. The nearest taxi and background shop lights soften as it crosses, then the lens settles on the road and the signs. There is a smaller shift to the counter and a third to the lanterns before the rise. The 27 motion guides, audio and duration are unchanged.

[Frames 0, 12, 32, 52, 65 and 93 from a 4K export](checks/d/iron.jpg) show the gutter and the roll into focus. Watched consecutive images at the start and checked the passing taxi and the drain edge. The film starts on a crisp casting, with the background diffuse. The fine rain against the bright road is much harder to see than the water on the cover. The [sound trace](measurements/D24Iron-sound.json) has 20.17 ms lag at all three probes.

[Camera readings](measurements/D24Film.json) come from the actual player viewpoint and the active CineCamera component. The first check mixed a cached focus distance and an input aperture, causing a false 0.058 dioptre mismatch. At this tick position Unreal has evaluated the new iris, while GetCameraView last evaluated focus on the previous tick. With those two fixed offsets the [60 pairs](measurements/D24Optics.csv) agree within 0.000016 dioptres and 0.000046 f-number. The position deviated by up to 1.57 cm from the continuous curve.

## The walk past the counter

![The messenger passes the cook and the seated customer, before and after](checks/d/passing.jpg)

The moving bag at 13 s looked like a floating block, with the strap ending halfway up the coat. The [views from behind, at the bag, at the folded hood and from the front](checks/d/bag.jpg) exposed both the gap and the near-spherical hood. A flat strap now runs through a buckle to the rings at the top of the satchel. The hood has a lower folded lip and a lining above the shoulder seams. A later front view caught the lapel intersecting the strap. Moving the upper webbing over the fold closed that split. The free arm passes beside the bag. There is no simulation of soft baggage or coat tails. At this range the rectangular bag corners and the ends of the hair are still quite angular.

## Along the gutter

![Plain rail, dull finish and retuned wet metal](checks/d/barrier.jpg)

In the first version smooth tubes passed straight through the posts and the safety strip stayed flat white. On the second, the weathered tape and joint showed up but the rails were nearly dry against the blue light. Restoring a small sharp highlight over the darker enamel helped the top edge without returning the glare on the bottom plate. The low comparison at the [cone and drain](checks/d/kerb.jpg) shows a scuffed band and darker joints with varied bevels. Those scuffs are static. The drain casting and the road use the previous geometry. Their spacing is too regular in a long view along the kerb.

The [first revision of the metal](measurements/D26Bench.json) took 23.636 ms on the fly-through and 29.483 ms across the slowest 1%. The guard blocked the walker at the original location and the gap still provided a route to the wall.

## Regeneration and the first view

Regenerated from empty kit, art, sound and studio directories with the command in the README. The run took 345 seconds including packaging. The [source audit](measurements/D27Sources.json) checked mesh data, surface assignments, texture dimensions, sound and the matching Unreal asset names. All 175 mesh streams and nine sound sources matched the working copy byte for byte. The library reopened in Blender with 18 collections and 3.50 m minimum centre spacing. The meshes total 1,501,404 source triangles before instancing and Nanite processing.

The six Cycles files had different file hashes. Four had identical pixels and the largest RGB change in the other two was 3 on an eight-bit channel. The [mural atlas](measurements/D27Pixels.json) differed at 0.062% of pixels, at most four levels. The [district audit](measurements/DDistrict.json) compared the saved placements with a fresh bake. It reproduced all 50,623 instances in 115 batches at the recorded precision. Changing just the seed from 620431 to 620432 produced 50,357 instances and a new transform signature.

![Left to right, original and first residency change. Rows show launch and then startup capture indices 5, 14 and 34.](checks/d/startup.jpg)

The warm review paths hid a startup issue. The signs were blank and the taxi was a faceted shell. Six sign atlases now stay resident and the first set of near meshes has a 512 KiB Nanite residency target per asset. That brought back the kitchen equipment and the entire luminous street from the first picture. The [intermediate run](measurements/D28Bench.json) averaged 23.932 ms and the slowest 1% averaged 29.370 ms. It peaked at 4,145 MiB on the board.

![First revision on launch, final fittings on launch, final fittings after 34 steps](checks/d/fixtures.jpg)

The first revision left holes in the luminous cabinets, the curved tubes above them and two bands on the cone and post. Added their meshes to the family of resident roots and included four small maps for bottles, menus, lantern paper and wear. The complete neon disc and cabinet stock now survive the initial view. The 512 MiB texture pool and 128 MiB Nanite pool remain unchanged. Exposure, reflections, small metal details and the spray still take a few frames to settle.

## Looking, landing and service

![After dismissing the slider, a look, a return, the inside of an upper façade, the restored pavement, a dive from the air lane and resuming the walk](checks/d/nav.jpg)

The [extended packaged check](measurements/DPlayer.txt) passed 24 observations. The input driver sends the movement and mouse axes to the player controller. After a slider drag, turning right and looking up changed yaw and pitch by 9.725° and 7.294°. The reverse input returned the view to 2° and 0°. The drone passed through the wall as designed. Toggling back above the blocked footprint restored the pavement point at X −19.038 m, Y −7.213 m. A fast descent over the open road held the lens at least 34 cm above the asphalt, and walking resumed there. [Two interrupted playbacks](measurements/DReplay.txt) returned to flight. The [complete playback](measurements/DPlayback.json) returned to walking. Its [pose samples](measurements/DPath.csv) and [lens measurements](measurements/DOptics.csv) repeated the focus test after regeneration.

The [stationary check](measurements/DService.json) counted 66 road vehicles, 311 walkers plus 37 stationary and crossing figures, 603 air vehicles and 16 searchlights. The first braking queue at a light was observed at 13 s and the first yield at 9 s. The minimum sampled gap along a lane was 2.087 m. The train nose passed at 4.7917 s and 34.7917 s. All six weather layers reported active emitters. These are population and once-per-second spacing checks. They do not prove continuous clearance in a turn or that every particle appears in a pixel.

## A van in the downpour

![F1 view with a fogged rectangle on the left and the same patch after the repair on the right](checks/d/f1-contact.jpg)

The [statistics overlay](checks/d/overlay.jpg) happened to catch the delivery van in front of a bright shop. A translucent surface under the vehicle approximates the shadow of the chassis and tyres. Its clear margin picked up fog on top of the fog already rendered over the road. The margin became a bright moving rectangle. The change disables fog application on just this shadow material.

The [edge measurement](measurements/DContact.json) uses the same 381 horizontal positions in each raw F1 image. For each position, compare display luma two pixels above and below the original edge. The signed mean step changed from +19.686 to −0.005 on a 0–255 scale. The median went from +21.162 to +1.507. Two parallel samples twelve pixels away had mean steps between −1.91 and +1.41 in the two views.

Inspected two 46-frame runs of the [approach, pass and departure](checks/d/contact.jpg) in downpour. The rectangular edge is gone from the tyre track and the orange reflection at the van’s nose. The headlight bloom still lights the falling water. Shadow density under the sill now falls away towards the centre line. The same material provides the [soft spot at a pedestrian’s foot](checks/d/shoe-contact.jpg), which still sits under the boot. These patches cannot follow a kerb or reproduce the changing shape of a true cast shadow.

## Final street and air review

Matched the two 4 s paths and lenses in [PLAN](PLAN.md), starting after 84 warm-up frames. Each image links to its 24 fps clip. The comparison photographs remain in the original reference directory.

| Packaged game, frame 42 | Real night photography |
|---|---|
| [![86% rain on the northbound walk](checks/d/street.png)](checks/d/street.mp4) | ![Wet avenue, photo 06](../references/photo-06-wet-crosswalk-avenue.png) |
| [![Climb between the high signs](checks/d/air.png)](checks/d/air.mp4) | ![Wet plaza, photo 07](../references/photo-07-scramble-wide.png) |
| [![Ground-level focus at the drain](checks/d/grate-4k.jpg)](checks/d/grate-4k.jpg) | ![Low angle, photo 05](../references/photo-05-puddle-lowangle.png) |
| [![Walking past the counter](checks/d/counter-4k.jpg)](checks/d/counter-4k.jpg) | ![Lanterns and shop clutter, photo 09](../references/photo-09-lantern-alley.png) |

**Water and exposure.** The headlamps now throw two long streaks across the lane towards the lens. The closest puddles pick up thin pieces of the lanterns. Their edges soften and rejoin in motion. Photo 06 has much brighter individual flecks all the way to the foreground, and narrower, more sharply broken coloured lines. At ankle height in photo 05 the surface reads sharply across much more of the frame than our opening focus pull. At the steep air angle our crossing stripes remain pale and diffuse but the specular path shortens considerably. Photo 07 offers a comparison of screen light against wet paint from a lower view, with a broader wash of colour over the junction.

**Density and depth.** The narrow shops carry several perpendicular blades, a luminous band and small badges per frontage. Their spacing around the top of the street view is tighter and more regular than 06. There is a darker gap between the large screens and the next lit offices in flight. Haze softens the railway and the last block much faster than in 06. A single amber lamp can still be distinguished from its neighbours, although the taxi beams bloom together over the road at their peak. Cyan and pink are strongest near the high panels. The street has more teal in the shadows than the photograph. The cooler window light and sparse warm rooms on the climb help avoid a fully saturated skyline.

**Scale and repeated forms.** Umbrellas sit a little above the counter lamps. The pavement is divided by kerbs, tactile tiles, bikes, rail joints, vending cases and shoulder-height menus. The gap between stools and the walking strip is wider and cleaner than in 09. Window bays and umbrellas repeat on long views. The moving train and the dark cabs below the road signs give a stronger scale reference than the remote light trails. The crowd is thinner than in 06 and 07. The shadow repair holds under the close van, but soft contact patches and stylised pedestrians still give the simulation away at a stop.

**Motion.** Inspected all 96 frames of the [street](checks/d/street.csv) and 96 of the [air pass](checks/d/air.csv). No holds or sudden façade substitutions. The largest mean luma steps were 2.373/255 at street frame 87 as the second vehicle entered the foreground and 0.642 at air frame 93 as the display moved out. [Peak regions](checks/d/peaks.jpg) show the headlamp moving at frame 94 (97.722 levels) and the white screen motif at 95 (132.308). The air peak is at the end of the shot, so the last crop repeats the last available image. Neither event is a scene-wide flash. Ripples in the headlamp reflection, tiny glyphs and rain over dark glass crawl slightly. Short soft edges follow fast lamps. No new light rectangle, conspicuous double vehicle or full-frame exposure pulse was visible. Thin covers and unshadowed fill can still leak light when inspected from behind.

## Delivered take

[![Six frames from the finished film](checks/d/last-train.jpg)](../Movies/Astra_RainLine.mp4)

The [presented live playback](measurements/DLive.json) lasted 60.000 s from the first play callback to return. Seventy-five camera samples moved monotonically forward in sequence time, from an eye at 16 cm to 304.22 m. A second play stopped with Esc. Both returned to the walk camera. The [saved Unreal asset audit](measurements/DImported.json) confirmed the 0–1439 film range at 24 fps, all 493 material assignments, 155 Nanite meshes of 175 and six Niagara systems. The [service trace](measurements/DService.json) matched the prior run byte for byte after the shadow fix, including 104 sampled occupied pedestrian crossings clear of road traffic.

The [render log](measurements/DRender.txt) records the real-time audio device, temporary recording mixer, full MRQ job and handoff to the player. The test driver invoked R with the default rain, a live window and sound. It selected a work directory for the output. The Windows Media Foundation H.264 file was copied byte for byte to [Movies/Astra_RainLine.mp4](../Movies/Astra_RainLine.mp4). At 639,449,936 bytes its SHA-256 is `2c36b5532c7437fee4c71b3e5c1e37014e33abe12565730836dffb50bcdba8e6`.

| Check | Observation |
|---|---|
| [Decode](measurements/DRender.json) | 1,440 frames at 3840 × 2160, 24 fps, H.264 High at 85.1 Mbit/s. Video duration 59.999875 s. Presentation intervals 41.625–41.667 ms. |
| [Frame analysis](measurements/DRender.csv) | No holds, black cuts or time gaps. Mean luma 17.579–117.018 over the 512 × 288 analysis raster. The bright fraction at or above 248 peaked at 0.705% on frame 111. Deep shadows below 2 covered 26.36% at frame 1141. |
| [AAC compared with the original mix](measurements/DRender-sound.json) | Stereo 48 kHz, 192 kbit/s, 60.010562 s. A constant 968 samples (20.167 ms) late at 15 one-second probes between 0.713 and 59.166 s. Normalized correlation 0.9932–0.9981 with no measurable drift between probes. Peak −10.28 dBFS and quietest interior 100 ms −36.83 dBFS. |
| [Frame time and memory](perf.md) | Mean 24.068 ms, slowest 1% 29.766 ms in the 1080p flight. The 4K R job ran offline for about 10 min 45 s including launch. |

Reviewed the full 1,440-frame decode in order, with larger consecutive views at the largest changes. The one-second samples cover [the drain and shops](checks/d/act-1.jpg), [train and ascent](checks/d/act-2.jpg) and [projection and crown](checks/d/act-3.jpg). Frame 428 has the largest change in mean brightness (3.1166 levels). A [near pole](checks/d/pole.jpg) slides across a white strip at the vending cabinet. The largest mean absolute pixel difference (31.3254 levels) occurs at frame 717 as the [lantern cable](checks/d/rail-sweep.jpg) passes the screen. The motion is continuous. Some strobing remains on the closest horizontal lines at 24 fps. At frames 937–939 a lit room crosses the left edge. The [projectors](checks/d/projectors-4k.jpg) recede through dark mullions and a shuttle crosses the view ahead of the [final skyline](checks/d/crown-4k.jpg). There is little shadow detail on the unlit façades in that climb.

Listened to the opening rain, the train pass and the high wind at the roof in the exported file. The wheel rhythm rises under the lanterns, then recedes. The last seconds are quieter than the street. UE issued an audio pre-roll warning at the start of the sequence. The decoded file has sound from the opening and the measured offset stays below half a frame. This export used the normal sound device and does not establish audio output on a machine with no device.

### Export recovery across restarts

In the [release recovery check](measurements/DRecovery.json) the first R stopped at tick 84. The game retained a 6,474,897 byte partial file and returned to the walking camera. The second R in the same process created an intact 96-frame excerpt through the rail crossing. On restarting the package and reusing the folder the exporter chose a third name. Both earlier files retained their full SHA-256 digests. The two complete movies decoded at 3840 × 2160 with stereo AAC. Unlike the full take, these excerpts start at nonzero frames (550 and 1036). The measured audio was 17.5 ms early at all six probes. The live sound device and view returned after all three operations, and P followed by Esc still worked in both sessions.

## The rain control in the release build

![Five matching views. From left to right, drizzle, midpoint and downpour.](checks/d/weather.jpg)

Left to right, the package starts at 0%, 50% and 100% rain. All three runs use the same 85 warm-up frames, fixed 24 Hz clock and 11 gallery positions. The rows show the opening street, low lens, lantern counter, railway approach and skyline. The [readbacks](measurements/DWeather.json) confirm that the starting wet layer matched each setting. The first street sample requested 5,292, 77,188 and 176,472 drops per second. Steam stayed at 385 requests per second at that camera. These are emission commands. They measure neither rainfall in physical units nor the number of visible streaks.

On the first street view the same patch of asphalt (x 490–1479, y 746–1015) rose from mean luma 32.02 to 52.08 and 55.79. Puddles merge, signs reflect down to the bottom edge and the junction recedes into haze. At 23 cm the wettest setting instead produces a *darker* mean in the same patch. The broad white reflection breaks into a narrower headlamp core and coloured patches around it. The sheltered stall is still readable and the back row of towers softens. The [player test](measurements/DPlayer.txt) checks dragging, wheel input and both endpoints during a running session, when surface moisture takes time to catch up.

## Walking the market

The [route](walk.md) follows the yellow tile strip, the passage between the shops, the narrower food street and the railway. The first crossing line cleared the guard and bollards but passed through the visible signal fitting. That mesh lacks a collision box. Shifted the suggested line 46 cm along the kerb and inspected the [crossing](checks/d/walk-5.jpg) and [view back to the entrance](checks/d/walk-6.jpg). The remaining ambient props can intersect a player who walks into them.

The [read-only editor test](../Tools/check_walk.py) obtains the actual capsule and Pawn collision profile from the walker. It sweeps the 29 cm radius, 88 cm half-height body 2 cm above kerb height. It checks support with downward traces at intervals of 25 cm or less. The [saved map](measurements/DWalk.json) cleared all 9 legs of the 191.5 m route and 22 lines across the street grid, including the gap beside the railway piers. The same lines also cleared a wider 49 cm radius. The 8,514 m of grid lines follow the main lanes and the back passages. The route overlaps some of those lines. Maximum sampled step height was 13 cm against a 31 cm step allowance. All four deliberate obstruction tests returned hits, on a guard, building, rail pier and perimeter barrier. The test covers 777 route samples and 34,078 grid samples. Movement, crowd interaction and rendering are separate from this static clearance check.

## Opening each build

![Initial window of each archive, A and B above, C and D below](checks/d/archive-launch.jpg)

Each archive started from its own Windows bootstrap with the original game HUD, an isolated user directory, no test camera and no resolution overrides. [Startup readbacks](measurements/DBoot.json) show 1920 × 1080 output, 71% TSR for A and 75% thereafter, Lumen GI and reflections with hardware tracing disabled. These are the first screenshots before texture streaming settles. The contrast between the sign faces in C and D shows why the residency changes matter on launch. The final cook reported zero errors and zero warnings. The [file inventory](measurements/DDelivery.json) records the package and clip digests.

## Result

**Implementation review · PASS · COMMITTED CHANGE.** The main player actions, route through the district, weather extremes, presentation, render, cancellation and recovery were exercised in packaged builds. The final 1080p measurements include the costs of the wet surfaces, moving population and sound. The brighter, shallower opening and the cool, quiet roof are the retained **EXPERIMENT** in visual treatment. Their effects on scale, exposure and motion are visible in the comparisons above. Photographic parity remains a subjective goal. The limits in the [README](../README.md) remain visible in close or unusual views.
