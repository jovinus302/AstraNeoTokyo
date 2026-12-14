# Frame-time measurements

## Method

Development Win64, 1920 × 1080 windowed with the real swap chain, VSync and frame cap off, DX12 SM6, no audio. This host has an i9-14900, 64 GB system memory and a GeForce RTX 3050 with 6 GB. Numbers here are from the packaged bootstrap, never PIE. The four-second fixed-step review captures are separate from performance runs.

Run `Tools/bench.ps1 -Presented -Name Run -Seconds 45 -Warm 260` in PowerShell and then `python Tools/timings.py Run`. The player starts UE's CSV profiler after warm-up, advances the camera by elapsed game time, ends profiling at the route marker, then waits for the CSV writer. No PNG captures in the benchmark. Raw samples sit in `Work/Run/RainLine.csv`. A separate nvidia-smi process records board memory, utilization, clock and power about every 250 ms, beginning before launch. The total includes the desktop and other applications. The UE `GPUMem/LocalUsedMB` counter reports local application usage during the route. Neither value is the size of the texture pool. The telemetry can miss excursions shorter than the sample interval.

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

Linearly interpolate the values at 78° horizontal FOV. The implementation lives in [RainPlayer.cpp](../Source/Astra/RainPlayer.cpp). The benchmark runs with the standard rain value of 86%.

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
