"""Compare measured player-camera positions and field of view to the authored take."""
import csv
import json
import math
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from sequence import optics, trajectory

WORK = Path(__file__).resolve().parents[1] / "Work"
SHOT = re.compile(r"ASTRA_SHOT tick=(\d+) time=([\d.]+) xyz=([\d.-]+),([\d.-]+),([\d.-]+) pitch=([\d.-]+) yaw=([\d.-]+) fov=([\d.-]+)")
LENS = re.compile(r"ASTRA_LENS tick=(\d+) time=([\d.]+) focus_cm=([\d.]+) fstop=([\d.]+) mm=([\d.]+)")


def check_lens(directory,log):
    samples = [tuple(map(float,m.groups())) for m in LENS.finditer(log)]
    if len(samples)<60:
        raise RuntimeError(f"Only received {len(samples)} camera lens readings")

    def measure(tick,ts,cm,stop,mm):
        # CurrentFocusDistance is a result cached by GetCameraView on the
        # previous tick. CurrentAperture is this tick's Sequencer input.
        frame = round(ts*24)
        want,_ = optics((frame-1)/24.)
        _,iris = optics(frame/24.)
        return (tick,ts,cm,stop,mm,want,iris,abs(100./want-100./cm),abs(stop-iris))

    rows = [measure(*s) for s in samples]
    with (directory/"optics.csv").open("w",newline="") as out:
        w = csv.writer(out)
        w.writerow(("tick","time_s","focus_cm","f_number","focal_mm","target_cm","target_f_number",
                    "power_error_dioptres","aperture_error"))
        w.writerows(rows)
    return {
        "lens_samples":len(rows),
        "focus_cache_offset_frames":-1, "aperture_offset_frames":0,
        "focus_min_cm":min(r[2] for r in rows),
        "focus_max_cm":max(r[2] for r in rows),
        "aperture_min_f_number":min(r[3] for r in rows),
        "peak_dioptre_error":round(max(r[-2] for r in rows),6),
        "peak_aperture_error":round(max(r[-1] for r in rows),6),
    }


def check(directory):
    log = (directory/"play.log").read_text("utf-8",errors="replace")
    first = log.partition("ASTRA_FILM_RETURN")[0]
    samples = []
    for m in SHOT.finditer(first):
        tick,ts,x,y,z,pitch,yaw,fov = map(float,m.groups())
        samples.append((ts,x,y,z,pitch,yaw,fov))
    assert len(samples)>=60 and samples[0][0]<1 and samples[-1][0]>59, samples[-3:]
    assert "ASTRA_MOVIE_CHECK complete errors=0" in log

    def errors(seconds,position):
        ax,ay,az,p,y,bank,mm = trajectory(seconds)
        target = math.degrees(2*math.atan(18./mm))
        return (math.dist((ax,ay,az),position[:3]),abs(p-position[3]),abs(y-position[4]),abs(target-position[5]))

    # Camera manager reads can lag Sequencer by a tick. Report the fitted offset.
    offset = min(range(-3,4),key=lambda i:sum(sum(errors(t+i/24,xyz)) for t,*xyz in samples))
    rows = []
    for t,*xyz in samples:
        measured = errors(t+offset/24,xyz)
        rows.append([t]+xyz+[round(v,4) for v in measured])
    summary = {
        "samples":len(rows),"start_s":rows[0][0],"end_s":rows[-1][0],"camera_read_offset_frames":offset,
        "peak_error_metres":max(r[-4] for r in rows),
        "peak_pitch_yaw_error_degrees":max(max(r[-3:-1]) for r in rows),
        "peak_fov_error_degrees":max(r[-1] for r in rows),
        "film_return":re.findall(r"ASTRA_FILM_RETURN (.+)",log),
        "control_return":re.findall(r"ASTRA_BACK (.+)",log)
    }
    if "--lens" in sys.argv or LENS.search(first):
        summary.update(check_lens(directory,first))
    with (directory/"poses.csv").open("w",newline="") as out:
        w = csv.writer(out)
        w.writerow(("time_s","x_m","y_m","z_m","pitch","yaw","hfov","distance_error","pitch_error","yaw_error","fov_error"))
        w.writerows(rows)
    (directory/"take.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))
    for group in range(3):
        w,h=420,236
        out = Image.new("RGB",(w*4,(h+17)*5),"#081117")
        draw = ImageDraw.Draw(out)
        for index in range(20):
            number = group*20+index
            x,y = (index%4)*w,(index//4)*(h+17)
            with Image.open(directory/f"{number:04d}.png") as im:
                out.paste(im.convert("RGB").resize((w,h),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+6,y+h+1),f"{number:02d} s",fill="#98e2e6")
        out.save(directory/f"reel-{group}.jpg",quality=93)
    if summary["peak_error_metres"]>.5 or summary["peak_pitch_yaw_error_degrees"]>.3 or summary["peak_fov_error_degrees"]>.3:
        raise RuntimeError("Camera departed from the authored track, see poses.csv")
    if summary.get("peak_dioptre_error",0.)>.012 or summary.get("peak_aperture_error",0.)>.02:
        raise RuntimeError("The lens did not follow the authored pull, see optics.csv")


if __name__=="__main__":
    check(WORK/sys.argv[1])
