# Frame-time measurements

## Final package · m-d

**41.55 fps average and 33.60 fps at the 1% low** on the RTX 3050 6 GB at 1920 × 1080 with sound and the initial heavy rain. Peak use for the entire board was **4,137 MiB** (4.04 GiB or 4.34 GB). The same flight at maximum rain also cleared 30 fps on both measures. Three individual frames across the two runs took more than 33.33 ms.

| Rain | Frames | Mean ms / fps | Slowest 1% ms / fps | P99 ms | Worst ms | Process peak MiB | Board peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [86% at startup](measurements/DTag.json) | 1,869 | 24.068 / 41.55 | 29.766 / 33.60 | 28.452 | 34.064 | 2,388 | 4,137 |
| [100% downpour](measurements/DMax.json) | 1,859 | 24.198 / 41.33 | 30.173 / 33.14 | 28.849 | 34.266 | 2,416 | 4,165 |

The [console readbacks](measurements/DSettings.txt) show High GI, Lumen screen probes and a reflection downsample factor of 1, with TSR reconstructing from 75% (1440 × 810). Both 45 s flights used the same Win64 Development package, D3D12, software Lumen, a 512 MiB texture pool and a 128 MiB Nanite streaming pool. The initial board reading was 1,739 MiB both times. The higher of the two peaks was 4.37 GB decimal, including the desktop.

- At **86%**, the [first measured frame](measurements/DTag-frames.csv) took 34.064 ms. All remaining intervals were under 33.33 ms. See [profiler counters](measurements/DTag.csv) and [218 board samples](measurements/DTag-board.csv).
- At **100%**, the [first measured frame](measurements/DMax-frames.csv) took 34.266 ms. One further 33.389 ms frame ended at 26.378 s, just after starting the main ascent. See [profiler counters](measurements/DMax.csv) and [218 board samples](measurements/DMax-board.csv).
- Recomputing the averages from the published intervals, including the 19 slowest samples in each run, reproduced the summaries to 0.001 ms. Both routes had 260 warm-up frames. The figures describe this path and machine. Initial program load, other camera positions and background activity can produce different stalls.

### Where the GPU time went

In the default run the GPU averaged 23.317 ms. The largest reported graphics pass was **Lumen reflections at 10.261 ms**, well above the 4 ms suggested in the [initial budget](PLAN.md). The road comparison below shows why this is worth the cost. Half-resolution tracing softened the moving water. The tighter shadows and fog stayed affordable, with 1.413 ms for shadow depths, 0.615 ms for shadow projection and 0.427 ms for volumetric fog. Nanite visibility and base shading averaged 1.445 and 1.632 ms. TSR took 2.050 ms. Translucency averaged 0.469 ms and rose to 0.580 ms at maximum rain. The [F1 capture](checks/d/overlay.jpg) shows a single frame with the separate queues.

The table groups the default flight by each frame’s end time as a fraction of captured time. All costs are means in ms except the final column.

| Route | Eye height at end | Frames | Frame | Reflections | TSR | Translucency | Worst frame |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–18% | 1.61 m | 310 | 26.078 | 10.688 | 2.056 | 0.392 | 34.064 |
| 18–37% | 1.71 m | 321 | 26.642 | 11.090 | 2.070 | 0.378 | 28.660 |
| 37–47% | 3.1 m | 173 | 25.981 | 11.710 | 2.048 | 0.350 | 28.063 |
| 47–58% | 13.2 m | 193 | 25.589 | 12.512 | 2.038 | 0.432 | 27.485 |
| 58–74% | 53 m | 320 | 22.536 | 10.294 | 2.028 | 0.439 | 31.773 |
| 74–88% | 156 m | 304 | 20.721 | 8.233 | 2.046 | 0.546 | 29.915 |
| 88–100% | 303 m | 248 | 21.787 | 8.337 | 2.064 | 0.738 | 30.878 |

### Six minutes in downpour

A longer [full-rain run](measurements/DSustain.json) covered the same positions over 360 s, with the train, crowd and weather diagnostics enabled. It averaged **23.857 ms (41.92 fps)** over 15,089 frames. The slowest 151 averaged **28.310 ms (35.32 fps)**. P99 was 27.649 ms. Only two frames exceeded 33.33 ms. The first took 34.6265 ms, and a 34.1389 ms frame ended at 210.59 s. [Individual intervals](measurements/DSustain-frames.csv) include both. Because the camera travels at one eighth of the original speed, use the 45 s tests above for comparisons with earlier builds.

[Board memory](measurements/DSustain-board.csv) peaked at **4,197 MiB** (4.40 GB decimal) from a 1,778 MiB baseline across 1,415 readings. [Process-local use](measurements/DSustain.csv) peaked at 2,391.35 MiB. The first and last positive local readings were 2,346.91 and 2,359.35 MiB. Minute means varied by under 10 MiB. That puts a bound on the observed variation during this trajectory. It cannot rule out longer-term growth or behaviour on another route.

| Minute | Frames | Mean frame ms | Mean local MiB | Peak local MiB |
|---|---:|---:|---:|---:|
| 1 | 2,365 | 25.364 | 2,360.89 | 2,383.41 |
| 2 | 2,315 | 25.924 | 2,359.68 | 2,383.41 |
| 3 | 2,310 | 25.966 | 2,365.19 | 2,383.54 |
| 4 | 2,432 | 24.672 | 2,368.69 | 2,390.35 |
| 5 | 2,847 | 21.074 | 2,359.30 | 2,390.35 |
| 6 | 2,820 | 21.277 | 2,365.12 | 2,391.35 |

The Unreal CSV reports zero local-memory use in 147 frames of the long flight, 25 frames of the default flight and 26 of the 45 s downpour flight. The zeros are present in the original profiler stream, including between positive readings at the same allocation. The mean memory column excludes them. All frame intervals and GPU times are positive and included. The peak figures and independent board readings are unaffected.

The [service trace](measurements/DSustain-service.json) covers the 360 s between the profile markers, excluding warm-up. Twelve trains passed at intervals of 29.9847–30.0186 s. The 360 once-per-second checks found at least 2.087 m between successive vehicle bodies on the same route. No vehicle occupied the checked section of road in the 996 samples with pedestrians crossing. The checks sample individual moments and route coordinates.

The 84 weather samples at or below 3 m averaged 15 active splash emitters, 17.94 runoff emitters and 23.86 vapour emitters. At or above 150 m these were all zero over 23 samples. Both regions retained 18 drop, nine sheet and one mist emitter. The wind gain in the sound controls rose from a mean 0.107 to 0.556 as the eaves gain fell from 0.428 to 0.001. The diagnostic records emitter activity and mixer controls. The film uses a separate sound mix.

To reproduce this run from the project root, use a fresh folder name.

```powershell
.\Tools\bench.ps1 -Name LongFlight -Presented -Warm 260 -Seconds 360 -Rain 1 -LiveSound -TraceSound -TraceService
python Tools\timings.py LongFlight
python Tools\service.py LongFlight
```

### Offline film

The delivered [4K MP4](../Movies/Astra_RainLine.mp4) was rendered with R in the same package. The complete job took about 10 min 45 s with startup, preview, five temporal samples, TAA, a 72° shutter and stereo audio. Across [2,446 board readings](measurements/DRender-board.csv) the peak was **5,266 MiB** (5.14 GiB or 5.52 GB decimal), up 3,527 MiB from the starting value. The offline export thus exceeded 5.50 GB decimal by 22 MB on the whole board, while interactive use stayed below the limit. All 1,440 pictures rendered at 3840 × 2160 without a fallback. The 24 fps here is the movie playback rate.

The [cancellation and retry test](measurements/DRecovery.json) reached 5,291 MiB on the whole board while restarting the export inside the same process. A further 4K excerpt in a new process with both earlier files present reached 5,226 MiB. These diagnostic excerpts are separate from the delivered film.

## Method

Development Win64, 1920 × 1080 windowed with the real swap chain, VSync and frame cap off, DX12 SM6. Audio was disabled through D13. D15 and later benchmarks include the real-time mixer. This host has an i9-14900, 64 GB system memory and a GeForce RTX 3050 with 6 GB. Numbers here are from the packaged bootstrap, never PIE. The four-second fixed-step review captures are separate from performance runs.

Run `Tools/bench.ps1 -Presented -Name Run -Seconds 45 -Warm 260 -LiveSound -TraceSound` in PowerShell and then `python Tools/timings.py Run`. The player starts UE's CSV profiler after warm-up, advances the camera by elapsed game time, ends profiling at the route marker, then waits for the CSV writer. No PNG captures in the benchmark. Raw samples sit in `Work/Run/RainLine.csv`. A separate nvidia-smi process records board memory, utilization, clock and power about every 250 ms, beginning before launch. The total includes the desktop and other applications. The UE `GPUMem/LocalUsedMB` counter reports local application usage during the route. Neither value is the size of the texture pool. The telemetry can miss excursions shorter than the sample interval.

Use the arithmetic mean of CSV FrameTime for average ms. For the 1% low, take the mean of the slowest ceiling(N / 100) samples, including hitches. Convert each interval to fps with 1000 / ms. The 99th percentile is a separate boundary. Queue timings overlap. Summing every CSV GPU counter would double count work. Use the overlay for graphics and asynchronous compute queue breakdowns.

| Route time | Eye in metres | Pitch, yaw |
|---|---|---|
| 0% | −24, −1.7, 1.42 | 4, 2 |
| 18% | −3, 0.65, 1.61 | 2, −12 |
| 37% | 21, −0.48, 1.71 | 12, 8 |
| 47% | 33, 0.45, 3.1 | 21, −4 |
| 58% | 28, 1.78, 13.2 | 21, −39 |
| 74% | 7, 0, 53 | −32, −18 |
| 88% | −21, −2, 156 | −27, 8 |
| 100% | −46, 0, 303 | −21, 31 |

Linearly interpolate the values at 78° horizontal FOV. The implementation lives in [RainPlayer.cpp](../Source/Astra/RainPlayer.cpp). The benchmark uses the standard 86% rain setting unless specified. To check the maximum, use a fresh name and add `-Rain 1` to the PowerShell command. The `frames.csv` file contains each frame interval with its cumulative end time and selected counters. The unabridged profiler capture stays in `Work` alongside it.

## A · Lighting choice

These passes cover the initial street and the first display revision before the extra counter detailing. Only the last two form a controlled GI comparison. The initial version differs in geometry, input resolution, fog, reflection sampling and light count.

| Run | Samples | Mean ms / fps | Slowest 1% ms / fps | P99 ms | Local peak MiB | Total peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| [Initial 58%](measurements/AHigh.json) | 4,327 | 10.397 / 96.18 | 17.217 / 58.08 | 14.959 | 2,014 | 4,556 |
| [71% screen probes](measurements/AFull.json) | 2,555 | 17.608 / 56.79 | 29.056 / 34.42 | 28.201 | 2,186 | 3,862 |
| [71% irradiance volume](measurements/ALite.json) | 2,783 | 16.167 / 61.85 | 29.175 / 34.28 | 27.215 | 2,085 | 3,891 |

The GPU driver reported by Unreal was 610.88. The captured console readbacks matched 71% TSR, reflection downsample 1 and Lumen gather mode 1 at High and 0 at Medium. For the cheaper pass add `-Exec "sg.GlobalIlluminationQuality 1,r.Lumen.FinalGatherMethod"`. See the [initial counters](measurements/AHigh.csv), [High counters](measurements/AFull.csv) and [Medium counters](measurements/ALite.csv).

High averaged 16.97 ms GPU time, including a 7.34 ms graphics-queue Lumen reflection pass. Medium saved 1.44 ms per frame with a comparable slowest 1%. High had a single 33.65 ms frame over budget and Medium a 66.89 ms outlier. The contact light at the food stand was more distinct at High. Keep software Lumen High for this block. Full tracing retained sharper fine breaks in the reflected lettering than downsample 2. This already exceeds the planned 4 ms reflection allocation. Recheck with the district and weather before locking quality. Hardware ray tracing and MegaLights are off. These results establish a working software path, with no claimed hardware RT speed comparison.

### Street gate

After the second detail and exposure review, the [m-a run](measurements/ATag.json) captured 2,484 frames in 44.985 s at 71% with High GI. The final frame interval averaged 18.110 ms (55.22 fps), with a 32.240 ms slowest percentile (31.02 fps), 30.865 ms P99 and 48.195 ms worst. Two frames exceeded 33.33 ms. [Application counters](measurements/ATag.csv) peaked at 2,187 MiB and [board readings](measurements/ATag-board.csv) at 4,583 MiB across 221 observations. Local memory has room, while long frames are close to the time limit.

## B · District and reflection resolution

These three packaged runs share the original 45 s path, 71% TSR, software Lumen High, the same VSync setting and the 86% atmosphere. The last two use the same build, B2. Only the reflection trace resolution changed between them.

| Run | Samples | Mean ms / fps | Slowest 1% ms / fps | P99 ms | Local peak MiB | Total peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| [First expansion](measurements/B1Perf.json) | 2,381 | 18.896 / 52.92 | 28.809 / 34.71 | 27.957 | 2,238 | 3,920 |
| [B2 full trace](measurements/B2Perf.json) | 2,142 | 21.004 / 47.61 | 33.446 / 29.90 | 31.892 | 2,240 | 4,766 |
| [B2 downsample 2](measurements/B2Down.json) | 2,768 | 16.253 / 61.53 | 26.753 / 37.38 | 25.902 | 2,207 | 4,635 |

[Full trace counters](measurements/B2Perf.csv) show 9.59 ms in graphics-queue Lumen reflections. [Factor 2](measurements/B2Down.csv) used 4.19 ms, taking the count above 33.33 ms from eight to zero. In the [same-camera crop](checks/b/reflect.jpg) the lower view has softer shapes inside the reflections and similar colour, length and breakup. Use factor 2, apply some of the saving to 75% TSR for the fine sign and cable detail, and retain the remainder for weather and traffic. Adjust with `-Exec "r.Lumen.Reflections.DownsampleFactor 1,r.ScreenPercentage 71"` on the benchmark script to revisit the sharper setting.

### District gate

The [m-b run](measurements/BTag.json) confirmed 75% input, High GI and downsample 2. In 44.985 seconds it delivered 2,602 frames at 17.288 ms mean (57.84 fps). P99 was 19.705 ms, the slowest 1% averaged 20.876 ms (47.90 fps) and one frame reached 34.867 ms. [Local accounting](measurements/BTag.csv) peaked at 2,257 MiB and [total board use](measurements/BTag-board.csv) at 4,341 MiB. The graphics queue reported a 4.97 ms Lumen reflection mean. The final gate also includes different skyline geometry, lighting and the new service links. The controlled B2 measurements above isolate the change in tracing resolution.

## C · All motion and Niagara enabled

Both 1080p Development runs used 75% input, software Lumen High, reflection factor 2, rain at 86%, 260 warm-up frames and all motion and precipitation systems.

| Run | Samples | Mean ms / fps | Slowest 1% ms / fps | P99 ms | Local peak MiB | Total peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| [Integrated C1](measurements/P1Bench.json) | 2,429 | 18.522 / 53.99 | 25.919 / 38.58 | 22.424 | 2,293 | 3,796 |
| [Gate m-c](measurements/CTag.json) | 2,451 | 18.359 / 54.47 | 25.136 / 39.78 | 22.306 | 2,300 | 3,954 |

The [gate run](measurements/CTag.csv) took 44.997 s. One frame exceeded 33.33 ms and reached 38.118 ms. The [board trace](measurements/CTag-board.csv) began at 1,604 MiB. Graphics-queue averages were 5.31 ms reflections, 2.11 ms TSR, 0.44 ms translucency and 0.40 ms volumetric fog. The [F1 view](checks/c/gpu.jpg) breaks out the concurrent compute work. The small change in time between C1 and the gate falls within ordinary run variation. Weather and crowds fit the frame allocation with room left for fine-detail polish. Neither run times the offline render.

## D · Street surface and lens tests

Three runs on the same D8 package use the 45 s route with 260 warm-up frames at 1080p. All include the new drivers and glass, kitchen animation, projection group, interior depth and second ripple scale. The two controls are `r.ScreenPercentage` for input to TSR and `r.Lumen.Reflections.DownsampleFactor` for reflection tracing relative to that input.

| Input and trace factor | Frames | Mean ms / fps | Slowest 1% ms / fps | P99 ms | Frames > 33.33 ms | Process / board peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| [75% · 2](measurements/D8Bench.json) | 2,420 | 18.589 / 53.79 | 25.144 / 39.77 | 24.086 | 0 | 2,325 / 3,799 |
| [75% · 1](measurements/D8Full.json) | 1,909 | 23.563 / 42.44 | 29.792 / 33.57 | 28.479 | 1 | 2,324 / 3,799 |
| [84% · 2](measurements/D8Hi.json) | 2,058 | 21.863 / 45.74 | 28.496 / 35.09 | 27.413 | 0 | 2,365 / 3,812 |

[Same-camera crops](checks/d/reflection-or-resolution.jpg) are in table order from left to right. The centre column resolves more distinct small wave fronts over the reflected board. The 84% case improves the thinnest lines of the high sign, but leaves a comparatively blurred reflection. I kept **75% with factor 1** for interactive play. The lighting and material changes since B leave 3.54 ms to the slowest-1% target in this run. The reflected rays are expensive, with [10.57 ms](measurements/D8Full.csv) of graphics-queue work versus [5.34](measurements/D8Bench.csv) at factor 2. The [84% trial](measurements/D8Hi.csv) was between them at 6.42 ms. The figures at the top of this page include the final kit and camera.

### Kitchen and shopfronts

The [D13b trial](measurements/D13bBench.json) kept 75% TSR and full tracing resolution. After the cook and diner meshes, higher-detail wet glazing, bottles, cloth hems and animated sky, [1,946 frames](measurements/D13bBench.csv) averaged 23.121 ms (43.25 fps). The slowest 1% averaged 28.910 ms (34.59 fps), P99 was 27.726 ms and the worst was 32.441 ms. The [board sample](measurements/D13bBench-board.csv) peaked at 3,878 MiB from 1,543 MiB. The process peaked at 2,330 MiB. The graphics queue still spent 9.93 ms on reflections. This trial predates the offline sound mixer.

### Offline MRQ tests

Each row is a packaged 3840 × 2160 H.264 excerpt through the moving lanterns, starting at frame 689. Measurements are full-board MiB, including desktop use, sampled every 250 ms. The increase is the peak less the first reading. GPU allocation outside the process changes over time. These are separate from interactive performance.

| Run | Shutter and temporal samples | AA | Output frames | Initial | Peak | Increase |
|---|---|---|---:|---:|---:|---:|
| D9Trial | Single sample | TSR | 84 | 1,884 | 5,694 | 3,810 |
| D11T3 | 108° × 3 | TSR | 84 | 1,472 | 5,313 | 3,841 |
| D11bTAA | 108° × 3 | TAA | 84 | 1,456 | 4,858 | 3,402 |
| D11bNo | 108° × 4 | None | 84 | 1,430 | 4,780 | 3,350 |
| D12bFilm | 72° × 5 | TAA | 72 | 1,428 | 4,863 | 3,435 |

The first 4K trial in this table exceeded 5.5 GiB of full-board use. A smaller preview did not fix it. The 72° TAA version retained readable lantern ribs during the tilt. On the same settings an 84-frame excerpt through the railway peaked at 4,781 MiB and a 67-frame high-altitude excerpt reached 4,789 MiB. The encoder remains at 4K throughout. See [the motion comparison](review-d.md).

### Rain shelter and sound

The [D15 measurement](measurements/D15Bench.json) includes real-time sound, 16 possible nearby shelter footprints, higher near-drop density and the angled stall lamps. In the [45-second flight](measurements/D15Bench.csv), 1,913 measured frames averaged **23.515 ms (42.53 fps)**. The slowest 1% averaged **28.983 ms (34.50 fps)**. P99 was 27.595 ms, worst was 32.358 ms. [Whole board](measurements/D15Bench-board.csv) climbed from 1,530 to 3,901 MiB, process-local maximum 2,333 MiB. The translucency line averaged 0.454 ms and reflections averaged 10.441 ms. No frames exceeded 33.33 ms. Folded lanterns and the final character work postdate this measurement.

One real-time device test exported [84 frames through the market wires](measurements/D15Live-sound.json). Peak board use was 4,994 MiB with the film, the progress window and two audio devices. The interactive frame budget does not apply to this operation.

### Counter lighting

The control and experiment used identical street geometry, prerecorded camera route, 75% TSR, software Lumen and live sound. The second run enables close virtual shadows on 10 existing canopy lamps. It also limits draw distance to 21.8 m and changes the light shape, so the difference describes the complete treatment.

| D18 | Mean | Slowest 1% | Above 33.33 ms | Shadow depths | Shadow projection | Peak board |
|---|---:|---:|---:|---:|---:|---:|
| [Off](measurements/D18Off.json), [passes](measurements/D18Off.csv) | 23.354 ms | 29.136 ms | 0 / 1,926 | 1.157 ms | 0.615 ms | [3,997 MiB](measurements/D18Off-board.csv) |
| [On](measurements/D18On.json), [passes](measurements/D18On.csv) | 23.854 ms | 29.513 ms | 1 / 1,886 | 1.417 ms | 0.615 ms | [3,990 MiB](measurements/D18On-board.csv) |

The mean difference is 0.500 ms. A 33.97 ms frame exceeded the budget with the lamps on. This is one pair of route measurements. A broader source and a further projector adjustment came later. The release measurements above include them.

### Headlights, shadow softness and lens

The [D21 run](measurements/D21Bench.json) with the larger kitchen light sources, brighter forward projectors, the lens filter and the working mixer averaged 23.499 ms across 1,914 frames. The slowest 1% averaged 29.038 ms, with one 33.420 ms outlier. [Pass breakdown](measurements/D21Bench.csv) and [board trace](measurements/D21Bench-board.csv) show 9.977 ms average reflection time, 0.450 ms translucency and 3,996 MiB peak board memory. These figures predate the smaller rain impacts, revised tail cones and new shuttle interiors. The cancel and retry check reached 5,084 MiB with two audio devices and a 4K target.

### Opening detail and the moving shadow

The [strap and road hardware build](measurements/D26Bench.json) averaged 23.636 ms with the slowest 1% averaging 29.483 ms. [Reserving the large sign faces and nearby Nanite clusters](measurements/D28Bench.json) averaged 23.932 ms and 29.370 ms. The build with the complete set of near fixtures then ran the [same route](measurements/DFinalBench.json) in 44.982 s of profiled time. Its 1,891 frames averaged 23.788 ms, the slowest 19 averaged 29.484 ms and the first frame was the only one longer than 33.33 ms at 36.434 ms. See [frame intervals](measurements/DFinalBench-frames.csv), [pass counters](measurements/DFinalBench.csv) and [board readings](measurements/DFinalBench-board.csv).

Peak board use in those runs was 4,055, 4,145 and 4,127 MiB, with different pre-launch baselines of 1,606, 1,766 and 1,739 MiB. A difference between two board peaks includes changes in other applications. Process-local maxima were 2,430, 2,351 and 2,351 MiB. No global streaming pool increase was required. The release build also removes fog from the small translucent contact shadows. See the [before and after](checks/d/contact.jpg) on the delivery van.
