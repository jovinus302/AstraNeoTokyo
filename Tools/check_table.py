r"""Verify the observed chopstick path and choose matching full-body frames to inspect.

Run from PowerShell with a packaged build:
.\Tools\view.ps1 -Path Still -Name Table -Frames 156 -Warm 46 -More "-Burst -CounterTrace -EyeX=-1469 -EyeY=-767 -EyeZ=166 -EyePitch=-9.38 -EyeYaw=34.2 -EyeFOV=64 -RainMask=31"
python Tools\check_table.py Table
"""
from pathlib import Path
import re
import json
import sys
from PIL import Image

base=Path(__file__).resolve().parents[1]/"Work"/sys.argv[1]
log=(base/"play.log").read_text(encoding="utf8",errors="replace")
rows=re.findall(r"ASTRA_BITE t=([\d.]+) seat=(\d+) lift=([\d.]+) reach=([\d.]+) tip=([\d.]+) mouth=([\d.]+) joints=([\d.]+)",log)
assert rows and "ASTRA_CAPTURE_COMPLETE" in log
assert all(test not in log for test in ("ASTRA_MISSING","Ensure condition failed","Failed to compile Material"))
frames=sorted(base.glob("[0-9][0-9][0-9][0-9].png"))
assert len(frames)>=145
data={}
for t,seat,*x in rows:
    data.setdefault(seat,[]).append([float(t),*map(float,x)])
report={}
for seat,samples in data.items():
    if len(samples)<145: continue
    clock,lift,span,tip,gap,joints=zip(*samples)
    assert min(lift)<.001 and max(lift)>.999, (min(lift),max(lift))
    assert max(joints)<.001 and max(tip)<.001
    assert max(span)<.528 and min(span)>.014
    assert min(gap)<.002 and max(gap)>.172
    report[seat]={"samples":len(samples),"seconds":round(max(clock)-min(clock),3),
        "shoulder_to_wrist_m":[min(span),max(span)],"max_contact_error_m":max(tip),
        "max_total_length_error_m":max(joints),"mouth_clearance_m":[min(gap),max(gap)]}
assert report
# The numerical checks are in seat space. Inspect actual displayed poses for
# visible separation, intersections, shadow popping and temporal artefacts.
w,h=510,287
grid=Image.new("RGB",(4*w,5*h))
ids=[round(j*(len(frames)-1)/19) for j in range(20)]
for j,index in enumerate(ids):
    with Image.open(frames[index]) as image:
        grid.paste(image.resize((w,h),Image.Resampling.LANCZOS),(j%4*w,j//4*h))
grid.save(base/"table.jpg",quality=95)
summary={"frames":len(frames),"sheet_indices":ids,"cycles":report}
print(json.dumps(summary))
(base/"table.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
