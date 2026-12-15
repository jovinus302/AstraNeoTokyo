# Astra · Rain Line

An explorable district at 02:00 in heavy rain. Follow the moving jellyfish towards the elevated railway, step into the food passage behind the vending machines or fly up through the signs to the glass observation deck.

[![Street view from the packaged game](docs/checks/d/street.png)](docs/checks/d/street.mp4)

## Play

**Download:** get `AstraRainLine-Win64.zip` (about 840 MB) from the [m-d release](https://github.com/jovinus302/AstraNeoTokyo/releases/tag/m-d), extract it and open `AstraRainLine\Astra.exe`. No Unreal install is needed. Cloning this repository gives the source project, not the packaged game.

In a local working copy that was packaged with the steps below, open **[`Builds\Windows\Astra.exe`](Builds/Windows/Astra.exe)**. Keep the Windows directory together. This is a Win64 Development build of Unreal Engine 5.9.0 using D3D12 SM6. The default window is 1920 × 1080. It uses 75% TSR, software Lumen for indirect lighting and reflections, Nanite, wet Substrate surfaces, volumetric fog and Niagara.

The [45-second flight](docs/perf.md) on this machine’s RTX 3050 6 GB averaged **41.55 fps** with a **33.60 fps 1% low**. At 86% rain peak memory was 4,137 MiB across the board, including the desktop.

Watch **[`Movies\Astra_RainLine.mp4`](Movies/Astra_RainLine.mp4)** for the one-minute film *Last Train*. The film follows a single moving camera from a drain in the market to the roofline, 304 m above the road.

Both outputs are local to this workstation. Each milestone also has a launchable copy at `Builds\Milestones\<tag>\Windows\Astra.exe` for `m-a`, `m-b`, `m-c` and `m-d`. The source and generated Unreal content are tracked in Git. The packages and final MP4 stay on disk outside Git.

| Input | Action |
|---|---|
| Mouse and WASD | Look around and move |
| Shift | Hold to walk or fly faster |
| Tab | Switch between walking and free flight. Land on a clear street below, or return to your last walking position if the landing is blocked. |
| Q / E | Descend / climb in flight. Left Ctrl and Space also work. |
| G | Open or close the rain slider. Click or drag on the track, or use the mouse wheel. |
| [ / ] | Hold to move towards drizzle or downpour |
| P | Play the 60-second Sequencer shot. Press again to stop. |
| R | Render the shot to a new 3840 × 2160, 24 fps H.264 movie using Movie Render Queue |
| F1 | Toggle Unreal’s GPU pass timings |
| H | Show or hide the guide |
| Esc | Stop playback, cancel a render, close a panel or quit |

The opening view starts at 86% rain. The [rain control](docs/checks/d/weather.jpg) changes the particles, wetness, lens diffusion, fog and ambience. In flight, hold Shift and E to climb above the market. The express crosses the avenue every 30 seconds.

**[Take the 90-second market walk](docs/walk.md)** for a map and six views along the way. Start by moving left through the gap beside the bicycle. Follow the yellow tiles towards the jellyfish, then turn left into the first passage.

### Export

R takes over the window and shows a preview, frame count and estimated time remaining. Allow about 11 minutes on this machine. Let it finish before closing the game. The normal package writes to `Builds\Windows\Astra\Saved\Movies\LastTrain_YYYYMMDD_HHMMSS.mp4`. Repeated names receive a suffix. Esc leaves any unfinished output with a `.partial` suffix. Playback and rendering return to the same player view and travel mode.

The film uses the current weather. The train and air lanes follow the sequence clock, while walkers, road vehicles and signals keep their simulation time. Their exact positions can differ between takes. Gameplay audio responds to the camera and weather. P and R use a separately timed, original stereo mix. The Windows encoder can produce a silent export if the game runs without audio or cannot create its offline mixer.

[![Opening focus, market street, counter, train, projections and skyline in the finished MP4](docs/checks/d/last-train.jpg)](Movies/Astra_RainLine.mp4)

## Rebuild

Use PowerShell in the project root with the editor and the packaged game closed. The checked-in map is `/Game/Maps/RainLine`. The sequence is `/Game/Astra/Film/LastTrain`. The local engine path is in [Tools/env.ps1](Tools/env.ps1). For another installation of the same version, set the session variable `ASTRA_ENGINE` to its Engine directory. The tested C++ toolchain is VS Build Tools 2026 with MSVC 14.50.

| Goal | Command |
|---|---|
| Package the saved project | `.\Tools\package.ps1` |
| Regenerate the city and cinematic, then package | `.\Tools\regenerate.ps1 -Seed 620431 -Rings 2 -Package` |
| Regenerate every art source, import, bake and package | `.\Tools\regenerate.ps1 -Seed 620431 -Rings 2 -AllArt -BlendFile -Package` |

The city command replaces the generated actors in the presentation map, the PCG point asset and the sequence. Vary `-Seed` for a different arrangement. `-Rings 0` is the short street grid. The supplied film and performance measurements use two rings. Omit `-Package` to stop after the editor bake. Every editor step runs from a Python script and exits on completion. No running MCP server is needed.

Only the full art command requires Blender 5.2 on PATH and Python with Pillow and NumPy. It generates the lettering without fonts, renders six original products in Cycles, builds the texture atlases and synthesizes the sound. The two checked-in panoramas in Tools came from this project. `Tools\capture_light.ps1` and the same command with `-Air` refresh them from a cooked district. `-ReuseStudio` can reuse the six product renders already in `Work\Studio`.

The Blender kit preserves local geometry, UVs, normals, material names and corner colours in `Work\Kit`. Unreal imports the meshes and builds the Substrate graphs. The optional `-BlendFile` also writes `Work\Astra.blend`, arranged by generator for inspection. Clear the selected objects’ location and scale in Blender to recover their authored pivots and metre scale. The UE materials and the street arrangement live in the project.

### Check a build

Open `/Game/Authoring/MarketPlan` to inspect the PCG layers. The editor audit compares the saved instances with a fresh bake, tries the adjacent seed and restores the original point asset. Run it after the editor target has built. The other two checks read back the materials, meshes and film properties and verify static walking clearance in the two-ring layout.

```powershell
. .\Tools\env.ps1
Invoke-AstraScript audit ASTRA_AUDIT_OK -NullRHI
Invoke-AstraScript check_imports ASTRA_IMPORTS_OK -NullRHI
Invoke-AstraScript check_walk ASTRA_WALK_OK -NullRHI
```

To check the original delivery on this machine, run `python Tools\verify_delivery.py` **before rebuilding**. It decodes the 16 review clips and the 4K film with FFprobe, checks local links and compares the packaged payloads and media to the [release inventory](docs/measurements/DDelivery.json). It also recomputes the frame times and memory peaks from the three published flights. It skips runtime folders such as Saved. A local rebuild can have different file digests.

The following checks run against the packaged game. Use a fresh name for each run. The review tools use Pillow, NumPy, FFmpeg and FFprobe. The benchmark also uses nvidia-smi. The game and its MP4 encoder require none of those command-line tools.

```powershell
.\Tools\view.ps1 -Path Controls -Name InputCheck -Presented -More "-LiveMix -NavigationTrace"
.\Tools\bench.ps1 -Name Flight -Presented -Warm 260 -Seconds 45 -LiveSound -TraceSound
python Tools\timings.py Flight
.\Tools\film.ps1 -Name Take -Path Film -Presented -Extra "-LiveMix"
python Tools\check_camera.py Take --lens
```

After a full art regeneration, `python Tools\check_sources.py` checks the intermediate files against the Unreal asset names. To inspect the optional Blender library, run `blender --background --factory-startup Work\Astra.blend --python-exit-code 1 --python Tools\check_library.py`.

## Known limits

- Shops are detailed sets. The walkable district ends at amber barriers. The distant skyline uses simpler geometry. The drone can pass through scenery.
- People, vehicles and shop fittings use repeated modular parts and procedural animation. Close views can reveal stiff joints, fabric intersections and flat passengers behind some windows. Collision is simplified. The traffic and walkers are ambient populations.
- Reflections and spray settle over the opening frames. Unreal can briefly warn that the film grain texture is still loading. Fine wires, emissive lettering, wet reflections and moving silhouettes can shimmer or retain a short history. Bright lamps can clip, and some unshadowed lights bleed around thin surfaces. Vehicle glass uses local panoramas that omit moving objects.
- The shelter mask approximates nearby awnings. Far rain sheets, ground ripples and splash particles are separate effects. The 4K export runs offline and takes several minutes.

See the [plan](docs/PLAN.md), [build log](docs/LOG.md), [measurements](docs/perf.md) and four reviews for the [first street](docs/review-a.md), [district](docs/review-b.md), [life and weather](docs/review-c.md) and [film](docs/review-d.md).
