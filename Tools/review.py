"""Encode checks and compute per-frame diagnostics on the raw game captures."""
from pathlib import Path
import argparse
import json
import csv
import shutil
import subprocess
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/"Work"


def inspect(src, out, label, count=96):
    out.mkdir(exist_ok=True,parents=True)
    files = [src / ("%04d.png"%i) for i in range(count)]
    if not all(f.is_file() for f in files):
        raise FileNotFoundError(next(f for f in files if not f.is_file()))
    with Image.open(files[0]) as first:
        w,h = first.size
    # Regional means isolate cuts and light changes from local motion. A peak is a
    # pointer for human inspection, never an automatic judgement of image quality.
    rows = []
    prev, two_ago = None,None
    for i,f in enumerate(files):
        with Image.open(f) as img:
            assert img.size==(w,h)
            thumbnail = img.convert("RGB").resize((640,360),Image.Resampling.BILINEAR)
            pixels = np.array(thumbnail,dtype=np.float32)
        lum = np.einsum('ijk,k->ij',pixels, np.array([.2126,.7152,.0722],dtype='f'))
        diff = np.abs(lum-prev) if prev is not None else np.zeros_like(lum)
        change = np.abs(lum-2*prev+two_ago) if two_ago is not None else np.zeros_like(lum)
        region = diff.reshape(9,40,16,40).mean(axis=(1,3))
        wide = float(np.abs(lum.mean()-prev.mean())) if prev is not None else 0
        rows.append(dict(frame=i,mean=round(float(lum.mean()),3),delta=round(float(diff.mean()),3),
                         exposure=round(wide,3),region=round(float(region.max()),3),
                         curvature=round(float(change.mean()),3),highlights=round(float((lum>=248).mean()*100),3)))
        two_ago,prev = prev,lum
    with (out/(label+".csv")).open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    movie = out/(label+".mp4")
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-start_number","0","-i",str(src/"%04d.png"),
                    "-frames:v",str(count),"-c:v","libx264","-profile:v","high","-preset","fast","-crf","16",
                    "-pix_fmt","yuv420p","-movflags","+faststart",str(movie)],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(movie),"-vf","scale=288:162,tile=8x6:padding=1:margin=1",
                    "-fps_mode","vfr","-q:v","2",str(src/"sheet-%02d.jpg")],check=True)
    shutil.copyfile(files[min(42,count-1)],out/(label+".png"))
    result = dict(frames=count,resolution=[w,h],
                  mean=round(float(np.mean([r["mean"] for r in rows])),2),
                  max={k:max(rows,key=lambda r:r[k])["frame"] for k in ("exposure","region","curvature","delta")},
                  peak_step=max(r['exposure'] for r in rows),peak_regional_step=max(r['region'] for r in rows),
                  holds=[r["frame"] for r in rows[1:] if r['delta']<.004])
    print(json.dumps(result,indent=2))
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("capture",help="Path relative to Work")
    parser.add_argument("milestone")
    parser.add_argument("label")
    parser.add_argument("--frames",type=int,default=96)
    args = parser.parse_args()
    inspect(WORK/args.capture,ROOT/"docs"/"checks"/args.milestone,args.label,args.frames)
