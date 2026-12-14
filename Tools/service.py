"""Measure the in-game service and signal cycle in a packaged run.

Run Tools/view.ps1 -Path Still -Name Service -Warm 921 -More "-RoadTrace -CrowdTrace -WeatherTrace"
or Tools/bench.ps1 -Name Service -Seconds 360 -Presented -TraceService before running this script.
This observes rendered-world transforms and component states.
"""
from pathlib import Path
import argparse
import json
import re
from statistics import mean

root=Path(__file__).resolve().parents[1]


def altitude(samples):
    """Compare emitter activity and logged audio gains at the two ends of a climb."""
    audio = []
    clouds = []
    for line in samples.splitlines():
        if "ASTRA_LEVEL " in line:
            levels = line.partition("ASTRA_LEVEL ")[2]
            audio.append({k: float(v) for k, v in re.findall(r"(\w+)=([.0-9-]+)", levels)})
        if "ASTRA_CLOUD_ACTIVITY " in line:
            z = re.search(r"eye=[^)]*Z=([.0-9-]+)", line)
            if z:
                active = {k: int(n) for k, n in re.findall(r"(\w+)=(\d+)/\d+", line)}
                clouds.append(dict(z=float(z[1]) / 100, **active))

    def group(rows, include):
        selected = [r for r in rows if include(r["z"])]
        if not selected:
            return {"samples": 0}
        return dict(samples=len(selected), mean={key: round(mean(r[key] for r in selected), 4)
                                               for key in selected[0] if key != "z"})

    return {label: {"active_emitters": group(clouds, cond), "audio_gains": group(audio, cond)}
            for label, cond in [("street_at_most_3m", lambda z: z <= 3),
                                ("air_at_least_150m", lambda z: z >= 150)]}


def evaluate(path):
    log=(path/"play.log").read_text(encoding="utf-8",errors="replace")
    assert not any(s in log for s in ("ASTRA_MISSING", "Ensure condition failed", "Failed to compile Material"))
    camera = "Stationary street camera at (-24, -1.7, 1.42) metres, fixed 24 Hz"
    samples = log
    flight = "ASTRA_CHECK Bench ::" in log
    if flight:
        finish = re.search(r"ASTRA_BENCH_FINISH (\d+) ticks ([\d.]+) seconds", log)
        assert finish and "ASTRA_BENCH_START" in log[:finish.start()], "Missing completed benchmark"
        seconds = float(finish[2])
        camera = f"Variable-rate flight over {seconds:.3f} s, excluding warm-up and CSV flush"
        samples = log[:finish.start()].split("ASTRA_BENCH_START", 1)[1]
    else:
        assert "ASTRA_CAPTURE_COMPLETE" in log and (path/"0000.png").is_file()
    def one(pattern):
        found = re.search(pattern,log)
        if not found:
            raise RuntimeError(pattern)
        return [int(q) for q in found.groups()]
    rail = [(float(t),float(y),float(v)) for t,y,v in re.findall(
        r"ASTRA_RAPID t=([.0-9]+) nose=([.0-9-]+) speed=([.0-9]+)",samples)]
    interval=[round(b[0]-a[0],4) for a,b in zip(rail,rail[1:])]
    assert interval and all(abs(span-30.)<.043 for span in interval),interval
    loops,drivers=one(r"ASTRA_ROAD loops=(\d+) vehicles=(\d+)")
    bands,shuttles,lights=one(r"ASTRA_SKY lanes=(\d+) shuttles=(\d+) searchlights=(\d+)")
    routes,walking,stopping=one(r"ASTRA_PAVEMENT routes=(\d+) commuters=(\d+) stopping=(\d+)")
    mask,batches,meshes=one(r"ASTRA_LIFE mask=(\d+) batches=(\d+) placements=(\d+)")
    assert mask==15 and min(loops,drivers,bands,shuttles,lights,routes,walking,stopping)>0
    spacing = [(float(t),float(gap),int(red),int(yielding)) for t,gap,red,yielding in re.findall(
        r"ASTRA_SPACING t=([.0-9]+) headway=([.0-9-]+) red=(\d+) yielding=(\d+)",samples)]
    foot = [float(d) for d in re.findall(r"ASTRA_PEDESTRIANS t=[.0-9]+ spacing=([.0-9-]+)",samples)]
    heights=[float(h) for h in re.findall(r"ASTRA_WALKER .*?height=([.0-9]+)",samples)]
    assert len(spacing)>32 and len(foot)>32 and heights
    if flight:
        assert abs(len(spacing)-seconds)<1.1 and len(foot)==len(spacing), "Incomplete service trace"
        assert abs(len(rail)-seconds/30.)<1.01, "Incomplete train trace"
    assert min(x[1] for x in spacing)>0.,spacing
    assert min(foot)>1.15,min(foot)
    halt=[t for t,_,count,_ in spacing if count]
    brake=[t for t,_,_,count in spacing if count]
    assert brake and halt,(brake,halt)
    crossings=re.findall(r"ASTRA_CROSS t=([.0-9]+) x=([.0-9-]+) y=([.0-9-]+) clear=(\d+)",samples)
    assert crossings and all(row[3]=="1" for row in crossings),[row for row in crossings if row[3]!="1"]
    effects={}
    for label in ("Drops","Sheet","Mist","Impact","Runoff","Vapour"):
        rows=[(int(n),int(q)) for n,q in re.findall(label+r"=(\d+)/(\d+)",samples)]
        assert rows and max(q for n,q in rows)>0,label
        effects[label]=dict(max_active=max(n for n,q in rows),mean_requested_per_s=round(mean(q for n,q in rows),1))
    data=dict(camera=camera,
        traffic=dict(loops=loops,drivers=drivers,samples=len(spacing),min_longitudinal_body_gap_m=min(x[1] for x in spacing),
                     first_observed_stopped_at_light_s=halt[0],first_observed_yield_s=brake[0]),
        pedestrians=dict(routes=routes,walking=walking,stationary_and_crossing=stopping,
                         sampled_minimum_phase_separation_m=min(foot),
                         sampled_active_crossings=len(crossings),occupied_crossing_samples=0,
                         observed_street_heights_m=[min(heights),max(heights)]),
        rapid=dict(nose_crossings_s=[t for t,y,s in rail],velocity_m_s=rail[0][2],intervals_s=interval),
        air=dict(corridors=bands,shuttles=shuttles,projectors=lights),
        moving_meshes=dict(batches=batches,instances=meshes),
        weather=effects,
        scope="Spacing samples once per second on each type of circuit. Longitudinal distances do not measure lateral or crosswalk clearance. FX counts are registered emitters and requested rates, not per-pixel counts.")
    if flight:
        data["altitude"] = altitude(samples)
        data["scope"] += " Times are on the world clock. Audio gains are control values, not measured loudness."
    output=json.dumps(data,indent=2)
    (path/"service.json").write_text(output+"\n",encoding="utf-8")
    print(output)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run",nargs="?",default="Service")
    args=parser.parse_args()
    evaluate(root/"Work"/args.run)
