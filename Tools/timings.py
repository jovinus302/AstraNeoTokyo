"""Read FCsvProfiler samples and simultaneous board telemetry. Preserve spikes."""
from pathlib import Path
import csv
import sys
import json
import math
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def load_csv(src):
    with src.open(encoding="utf-8-sig",errors="replace",newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    # The profiler may extend the header and repeat it immediately before metadata.
    while rows and rows[-1][0:1]!=header[0:1] and (not rows[-1] or rows[-1][0].startswith('[')):
        rows.pop()
    if len(rows)>1 and rows[-1][0:1]==header[0:1]:
        header = rows.pop()
    def floats(row):
        data = []
        for v in row[:len(header)]:
            try:
                data.append(float(v))
            except ValueError:
                data.append(0.)
        return data+[0.]*(len(header)-len(data))
    return header,np.array([floats(r) for r in rows[1:] if r and r[0:1]!=header[0:1] and not r[0].startswith("[")])


def summarize(folder):
    log = (folder/"play.log").read_text(encoding="utf-8",errors="replace")
    finish = re.search(r'ASTRA_BENCH_FINISH (\d+) ticks ([\d.]+) seconds',log)
    if not finish:
        raise RuntimeError("Incomplete route, refusing to report partial timing")
    h,data = load_csv(folder/"RainLine.csv")
    names = {n:i for i,n in enumerate(h)}
    time = data[:,names['FrameTime']]
    if not np.all(np.isfinite(time) & (time > 0)):
        raise RuntimeError("Missing or non-positive frame time")
    if len(time)<2 or abs(time.sum()/1000-float(finish[2])) > .45:
        raise RuntimeError("CSV duration does not match the completed route")
    bad = math.ceil(len(time)/100)
    avg = time.mean()
    low = np.sort(time)[-bad:].mean()
    report = {"frames":len(time),"milliseconds":round(time.sum(),2),"avg":round(avg,3),"avg_fps":round(1000/avg,2),
              "p99":round(np.percentile(time,99),3),"low_mean":round(low,3),"low_fps":round(1000/low,2),
              "worst_ms":round(time.max(),3),"over_33":int((time>100/3).sum())}
    report["slowest_frames"] = bad
    ready = re.search(r"ASTRA_READY player at [^\r\n]+ rain ([\d.]+)",log)
    if ready:
        report["initial_rain"] = float(ready[1])
    if (folder/"Board.csv").exists():
        with (folder/"Board.csv").open() as f:
            gpu = [r for r in csv.reader(f) if len(r)==5 and r[1].strip().isdigit()]
        if gpu:
            report["peak_board_MiB"] = max(int(r[1]) for r in gpu)
            report["initial_board_MiB"] = int(gpu[0][1])
            report["board_samples"] = len(gpu)
    columns = [(h[i], round(d.mean(),4),round(np.percentile(d,99),4),round(d.max(),4)) for i,d in enumerate(data.T)]
    with (folder/"columns.csv").open("w",newline="",encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["Name","Mean","P99","Peak"])
        out.writerows(columns)
    if "GPUMem/LocalUsedMB" in names:
        report['peak_process_MiB'] = round(data[:,names["GPUMem/LocalUsedMB"]].max(),2)
    gpu_cols = ["GPUTime","GPU/LumenReflections","GPU/TemporalSuperResolution","GPU/NaniteBasePass",
                "GPU/NaniteVisBuffer","GPU/RenderDeferredLighting","GPU/VolumetricFog","GPU/Translucency"]
    report['gpu_avg_ms'] = {n:round(data[:,names[n]].mean(),4) for n in gpu_cols if n in names}
    # Keep complete frame intervals and selected counters together. Elapsed
    # time is the end of the recorded interval, relative to CSV capture.
    keep = ["FrameTime", *gpu_cols, "GPU/ShadowDepths", "GPU/ShadowProjection", "GPUMem/LocalUsedMB"]
    keep = [key for key in keep if key in names]
    samples = data[:,[names[key] for key in keep]]
    with (folder/"frames.csv").open("w",newline="",encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["index","end_ms",*keep])
        for i,(t,row) in enumerate(zip(np.cumsum(time),samples)):
            out.writerow([i,round(t,5),*row])
    text = json.dumps(report,indent=2)
    (folder/"summary.json").write_text(text+"\n")
    print(folder.name,text)


if __name__=="__main__":
    for item in sys.argv[1:]:
        summarize(ROOT/"Work"/item)
