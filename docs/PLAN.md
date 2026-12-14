# Astra · Rain line

## Proposition before construction · 2026-12-14 20:26 KST

The player needs a walkable, flyable, believable 02:00 rain district on this RTX 3050, with an authored one-minute journey and a reproducible Windows build. Walking, Tab, the rain control, P, R and F1 must work in the game. Keep UE 5.9.0, use only original procedural art, invented lettering and brand shapes, preserve the initial checkout and keep all deliverables local. Test a Development package at 1920×1080, at least 50% internal, targeting ≤33.3 ms and <5.5 GB local GPU memory.

**EXPERIMENT** · A warm, human-scale covered market facing a cold, high-rise rail crossing should establish distance and scale more effectively than evenly lit canyons. Let the street be brightest below 18 m. Vary the mix of lit and unlit glass, glyph density, exposure and storefront depth. A modular kit, seeded point grammar and separated lighting/material controls let the art direction change without hand-relaying the district. A fully hand-set district would spend the budget on repetition. Thousands of individual dynamic lights would cost too much. Compare fixed views against the photos, inspect temporal stability in motion and profile the chosen lighting path. Open decisions include Lumen mode, fog density, sign luminance and internal scale. Choose by observation. Hypothesis review **SOUND** for this time box.

## Geometry and grammar

Use metres in this plan, UE X forward, Y right, Z up. Put the origin in the middle of a northbound market street. The main band runs X −40 to +40, with a crossing near +40, lanes, painted crossings, kerbs, drains and shops behind the two pedestrian strips. Aim for a 13–16 m canyon here. Storeys 3.2–4.5 m, shop bays 4–7 m, doors 2.1 m. Sightline ends in a luminous junction and a different tower silhouette. Span the crossing with an elevated railway. Put secondary passages, food carts, utility lanes and wider arterials on a repeating grid around this spine. Step back the 150–300 m tower shafts above darker retail podiums. Terminate the horizon with a second, cheaper ring of towers, antennas and beacons.

- Start with a stable seed. PCG cell points own block centres, extents, height, direction and use. Reserve road, intersection and rail corridors before subdividing.
- Derive perimeter points and orientations in local coordinates. Split frontages by width, choose facade, glazing, canopy, plant equipment and setbacks with independent stable random streams. Cluster related shop signs and lanterns. Break silhouette with offset blades, brackets, exposed utility risers, roof apparatus and occasional oversized animated panels.
- Snap clutter sockets to the frontage, leave walking and traffic lanes open, reserve headroom. Bias density toward corners and the hero block. Use instanced meshes, Nanite for the static kit, screen/distance budgets for small parts and cheaper far facades.
- Generate and import the original mesh kit with Blender 5.2 and UE editor scripting. Generate textures and lettering from primitives, strokes and noise. No text, logos, shop designs, people or identifiable objects sampled from the references.

## Lighting and surfaces

Start with software Lumen GI and reflections, mesh distance fields, one low-intensity cool directional source, sky fill, exponential height and volumetric fog. Test lower Lumen cost against the default before locking. No dependence on MegaLights or experimental fog scattering. Bound the sources affecting a street view to roughly 20 nearby unshadowed fixtures, a few larger pools of light and emissive surfaces. Spend the light budget on believable direction, falloff, fog and wet highlights. Use fixed night exposure, soft highlight rolloff and restrained bloom. Keep dark intervals between signs.

Use Substrate shading. Wet asphalt and pavers need varied aggregate, dirt, cracks, wear, irregular puddle coverage, darkening, roughness contrast, circular ripples and broken elongated reflections. Painted lane markings must retain their diffuse colour. Provide ribbed sheet metal, concrete, enamel, fittings, dark glass with runoff, room/window patterns, wood, fabric, sign box and tubing, animated LED and hologram faces, lantern paper, vehicle paint, umbrella, steam, rain, splash, light trail and sky materials or parameterized variants. Separate material detail from geometry where it saves memory.

| GPU work at 1080p | Initial ceiling (ms) |
|---|---:|
| Visibility, Nanite, depth | 4.0 |
| Base pass, decals, velocities | 4.0 |
| Lighting and shadows | 3.5 |
| Lumen GI, scene and probes | 5.5 |
| Lumen reflections | 4.0 |
| Sky, fog and scattering | 2.5 |
| Translucency, Niagara | 2.0 |
| TSR and post | 5.5 |
| Remaining work and reserve | 2.3 |
| Total | 33.3 |

Initial texture pool 512 MiB and Nanite streaming 128 MiB. Monitor local residency with the desktop present. Keep game/render threads below the GPU budget. Profile the packaged game with the same path and window between settings. Record average frame time, slowest 1% mean and 99th percentile, equivalent fps, sample count, resolution, Lumen path and peak memory. Distinguish total board use from application memory.

## Motion and camera

Use independent lanes for ground traffic and aerial streams, a ~30 s rail cycle, umbrella figures at pedestrian speed, animated room lights and drifting steam. Rain control should affect droplets and the wider weather. Niagara handles foreground streaks, splash and drip detail, soft sheets and steam with height fog for distant extinction. Review fast-moving edges for TSR trails. First-person walking follows paving. Drone shares heading at handoff.

### Fixed milestone checks

Use matching 16:9 views every milestone. Coordinates below are in metres, angles in degrees, positive pitch looks up. Interpolate along each path over 4 s at 24 fps. Warm up first. Save screenshots and a movie from each, examine all frames for transient changes and compare representative frames with the nearest photo.

| Path | Start XYZ | End XYZ | Pitch, yaw | Horizontal FOV |
|---|---|---|---|---|
| Street | −24, −1.7, 1.42 | −14, −0.7, 1.66 | 4, 2 | 78 |
| Air | −36, 1, 34 | −18, −1, 46 | −38, 1 | 80 |

Use photo 06 for street scale and sheen and photo 07 for wide context, with 05 for puddles and 09/10 for close frontage. No aerial photograph was supplied. Compare density, scale, bloom, colour, haze and reflection behaviour explicitly. Use illustrations only to check composition. For performance follow the same deterministic route through a street, junction, climb and skyline after warmup. Validate no missing assets or shader failures in cook and launch logs. Check input, weather endpoints, collision, playback, render and return.

### Sequencer · 60 s at 24 fps

| Seconds | Camera beat |
|---|---|
| 0–10 | Near pavement, graze the puddle and crossing stripes, lift to passing umbrellas. |
| 10–21 | Drift along lanterns and hot food, reveal the opposite wall in reflection. |
| 21–31 | Reach the junction, widen for rail and traffic, look up through signs. |
| 31–45 | Climb between blade signs and stepped glass. Pick up passing air lanes. |
| 45–55 | Clear the upper roof line into fog and moving searchlights. |
| 55–60 | Ease out to the layered skyline and hold the final composition. |

Target 3840×2160 H.264 through Movie Render Queue, explicit filename. Fall back to 2560×1440 on demonstrated 4K memory failure. Verify duration, dimensions, playability and representative frames from the actual MP4.

## Gates

1. **m-a** · First packaged, lit, dressed market block. Iterate on materials, scale and light first.
2. **m-b** · Seeded district, passages, towers and distant detail. Check cost and vistas.
3. **m-c** · Animated street, railway, sky traffic and weather. Check paths, looping, intensity and motion.
4. **m-d** · Sequencer, MRQ, performance pass, polish and instructions. Validate the delivered build and film.

Each gate includes two camera checks, a review with concrete repairs and recheck, a log entry and a local commit and tag on main. Keep the latest packaged build in the repository directory. Preserve evidence and source for rebuilding earlier stages. The six-hour clock starts at 20:25 KST. Protect launchability, then the street, film, expansion and life in that order.
