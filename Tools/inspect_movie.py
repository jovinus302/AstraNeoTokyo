"""Decode the submitted take from end to end and write a compact timing and image report."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image, ImageDraw

W, H, RATE, TOTAL = 512,288,24,1440
ROOT = Path(__file__).resolve().parents[1]


def probe(movie, flag, entries):
    report = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                                     flag,"-show_entries",entries,"-of","json",str(movie)])
    return json.loads(report)


def inspect(movie, out):
    out.mkdir(parents=True,exist_ok=True)
    stream = probe(movie,"-show_streams","stream=codec_name,profile,r_frame_rate,avg_frame_rate,time_base,width,height,duration,bit_rate,nb_frames")["streams"][0]
    # MP4 video sample PTS give the presentation order. Reorder B pictures
    # here and check the raster count in the independent decode below.
    times = probe(movie,"-show_packets","packet=pts_time")["packets"]
    pts = np.sort([float(row["pts_time"]) for row in times])
    assert len(pts)==TOTAL and float(stream["duration"])>59.99
    # WMF quantizes the last presentation duration to the 24 kHz track clock.
    assert Fraction(stream["r_frame_rate"])==RATE and abs(float(Fraction(stream["avg_frame_rate"]))-RATE)<.001
    assert stream["codec_name"]=="h264" and (stream["width"],stream["height"]) in [(3840,2160),(2560,1440)]
    cmd = ["ffmpeg","-xerror","-v","error","-i",str(movie),"-an","-map","0:v:0","-vf",
           f"scale={W}:{H}:flags=bilinear","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"]
    last = first = None
    rows = []
    reel = Image.new("RGB",(W*4,(H+20)*5),"#081117")
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as reader:
        frame = 0
        while True:
            buf = reader.stdout.read(W*H*3)
            if not buf: break
            im = np.frombuffer(buf,dtype=np.uint8).reshape(H,W,3)
            if frame%RATE==6:
                index = (frame//RATE)%20
                x,y = (index%4)*W,(index//4)*(H+20)
                reel.paste(Image.fromarray(im),(x,y))
                ImageDraw.Draw(reel).text((x+7,y+H+2),f"{frame//RATE:02d} s    /    {frame:04d}",fill="#b3e4e1")
                if index==19:
                    reel.save(out/f"act-{frame//(RATE*20)+1}.jpg",quality=93)
            # CIE weights on the decoded display-referred values, same basis throughout the take.
            a = im.astype("float32")
            luma = a[:,:,0]*.2126 + a[:,:,1]*.7152 + a[:,:,2]*.0722
            if last is None: last=luma
            if first is None: first=luma
            delta = np.abs(luma-last)
            accel = np.abs((luma+first)*.5-last)
            blocks = delta.reshape(9,32,16,32).mean(axis=(1,3))
            y,x=np.unravel_index(np.argmax(blocks),blocks.shape)
            rows.append(dict(frame=frame,pts=round(pts[frame],6),mean=round(float(luma.mean()),3),
                             mean_step=round(abs(float(last.mean()-luma.mean())),4),
                             absolute_difference=round(float(delta.mean()),4),
                             curvature=round(float(accel.mean()),4),tile=round(float(blocks[y,x]),4),
                             column=int(x),row=int(y),white_pct=round(float((luma>=248).mean()*100),4),
                             black_pct=round(float((luma<2).mean()*100),4)))
            first,last = last,luma
            frame+=1
        if reader.wait()!=0:
            raise RuntimeError("Frame decoder reported an error")
    assert len(rows)==TOTAL
    with (out/"motion.csv").open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    active = rows[1:]
    summary = {
        "stream":stream,"size_bytes":movie.stat().st_size,"decoded_frames":len(rows),
        "timestamp_step_min_ms":round(1000*float(np.diff(pts).min()),6),
        "timestamp_step_max_ms":round(1000*float(np.diff(pts).max()),6),
        "analysis_raster":[W,H],"holds":[r["frame"] for r in active if r["absolute_difference"]<.002],
        "largest_events":{key:[(r["frame"],r[key]) for r in sorted(active,key=lambda r:-r[key])[:5]]
                          for key in ("mean_step","absolute_difference","curvature","tile","white_pct","black_pct")},
        "mean_range":[min(r["mean"] for r in rows),max(r["mean"] for r in rows)]
    }
    (out/"report.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary))
    if summary["holds"] or summary["mean_range"][0]<3 or abs(np.diff(pts)-1/RATE).max()>.001:
        raise RuntimeError("Timing, hold or black-frame anomaly. Inspect neighboring frames.")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("movie",type=Path)
    parser.add_argument("--out",type=Path,default=ROOT/"Work"/"Decoded")
    args=parser.parse_args()
    inspect(args.movie,args.out)
