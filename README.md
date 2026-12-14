# Astra · Rain Line

A first-person night market in Unreal Engine 5.9.0. Follow the jellyfish screen to the crossing or turn into the narrow food passage at the first zebra. The project is built for the local RTX 3050 6 GB workstation.

## Run

Open `Builds\Windows\Astra.exe` in this checkout. Keep its Windows directory together. A self-contained copy of the milestone build is in `Builds\Milestones\m-a\Windows`. Development Win64, D3D12 SM6, 1920 × 1080 windowed.

| Input | Action |
|---|---|
| Mouse, WASD | Look and walk |
| Shift | Accelerate |
| Tab | Fly or land on a clear street below. Over a building return to the previous walk position. |
| Q / E | Descend / ascend in flight. Ctrl / Space also work. |
| G | Open the rain control. Drag along its track or use the wheel. |
| [ / ] | Move toward drizzle / downpour |
| F1 | Toggle Unreal GPU timings |
| H | Controls |
| Esc | Close the open panel, close help or exit |

## Regenerate

Close the editor and package. Use PowerShell from the repository root. The default editor path is in `Tools/env.ps1`. To use a different installation of 5.9 set the session variable `ASTRA_ENGINE` to its Engine folder.

```powershell
.\Tools\regenerate.ps1 -Seed 620431 -Rings 0
.\Tools\package.ps1
```

Regeneration replaces the generated district, lighting rig and player start in the RainLine map. The assets are checked in, so changing the seed needs the engine and VS Build Tools only. The editor command-line process exits when its Python script finishes. To rebuild the source art too, add `-AllArt` to the first command. This needs Blender 5.2 on PATH and local Python with Pillow and NumPy. Optionally add `-BlendFile` to save a Blender mesh library under Work. `-ReuseStudio` skips the six Cycles renders if their sources already exist in `Work/Studio`. A clean art build takes longer. `-Package` on the generation command includes the packaging step.

The Blender kit and procedural textures are original. Tool scripts generate all strokes and icons without fonts, photographs or extracted reference artwork. A small binary transfer format preserves corners, UVs, labels, normals and paint between Blender and the UE importer. The editor constructs Substrate graphs and a seeded PCG bake with instancing batches. Runtime play needs no Blender, Python, editor or MCP service.

## Checks and scope

See [plan](docs/PLAN.md), [journal](docs/LOG.md), [street review](docs/review-a.md) and [measurement method](docs/perf.md). Use `Tools/view.ps1 -Path Controls -Name ControlTest -Presented` for a Development input check. Review clips use FFmpeg from PATH. The native game does not use FFmpeg.

This first milestone contains one finished market block. Atmospheric density responds to rain intensity. Moving rain, traffic and the film belong to the later milestones. The drone is a free camera and can enter solids. Shops are scenery. Unshadowed local lights can bleed around thin walls. Small wires, distant characters on signs and edges reflected in puddles can shimmer.
