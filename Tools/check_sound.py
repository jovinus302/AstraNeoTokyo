"""Verify the AAC decode and the cue positions against the generated, lossless mix."""
import argparse
import json
from pathlib import Path
import subprocess
import wave
import numpy as np

RATE=48000
ROOT=Path(__file__).resolve().parents[1]


def db(level):
    return round(float(20.*np.log10(max(level,1.e-8))),3)


def lag_test(out,source,centre):
    # Cross-correlate one second of the AAC decode against a local part
    # of the authored mix. Positive lag means the movie's audio is late.
    span=RATE
    h=min(len(out)-span,max(0,centre-span//2))
    if h<0: raise RuntimeError("Need at least one second to check sync")
    a=out[h:h+span].mean(axis=1)
    start=max(0,h-RATE//2)
    b=source[start:h+span+RATE//2].mean(axis=1)
    size=1<<int(np.ceil(np.log2(len(b)+len(a))))
    power=np.fft.irfft(np.fft.rfft(a[::-1],size)*np.fft.rfft(b,size),size)
    offset=int(np.argmax(power[span-1:len(b)]))
    reference=b[offset:offset+span]
    norm=np.sqrt(np.sum(a*a)*np.sum(reference*reference))
    score=float(np.dot(a,reference)/max(1.e-7,norm))
    return {"second":round(centre/RATE,3),"delay_samples":h-start-offset,
            "delay_ms":round(1000.*(h-start-offset)/RATE,3),"correlation":round(score,4),
            "level_dbfs":db(np.sqrt(np.mean(a*a)))}


def inspect(movie,report,reference,first):
    info=subprocess.check_output(["ffprobe","-v","error","-show_streams",
         "-show_entries","stream=index,codec_type,codec_name,start_time,duration,bit_rate,channels,sample_rate","-of","json",str(movie)])
    streams=json.loads(info)["streams"]
    audio=next((s for s in streams if s["codec_type"]=="audio"),None)
    if not audio: raise RuntimeError("No audio track in the requested sound render")
    picture=next(s for s in streams if s["codec_type"]=="video")
    seconds=float(picture["duration"])
    raw=subprocess.check_output(["ffmpeg","-xerror","-v","error","-i",str(movie),"-vn","-ac","2",
                                 "-ar",str(RATE),"-f","f32le","-"])
    out=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
    with wave.open(str(reference),'rb') as f:
        assert f.getnchannels()==2 and f.getframerate()==RATE and f.getsampwidth()==2
        authored=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('f').reshape(-1,2)/32768.
    source=authored[first*2000:]
    # Pad the source for the AAC access units bracketing the cut.
    source=np.pad(source,((0,RATE),(0,0)))
    probes=[lag_test(out,source,int(t*RATE)) for t in np.linspace(.713,seconds-.834,min(15,max(3,int(seconds))))]
    rms=np.sqrt(np.mean(out**2,axis=0))
    peak=np.max(np.abs(out),axis=0)
    blocks=out[:len(out)//4800*4800].reshape(-1,4800,2)
    window=np.sqrt(np.mean(blocks*blocks,axis=(1,2)))
    keys=("codec_name","channels","sample_rate","start_time","duration","bit_rate")
    results={"audio":{k:audio.get(k) for k in keys},"video_seconds":seconds,"first_frame":first,
        "decoded_sample_frames":len(out),"peak_dbfs":[db(p) for p in peak],"rms_dbfs":[db(r) for r in rms],
        "min_100ms_interior_dbfs":db(np.min(window[3:-4])),"probes":probes}
    report.write_text(json.dumps(results,indent=2)+"\n",encoding='utf-8')
    print(json.dumps(results))
    if audio["codec_name"]!="aac" or int(audio["sample_rate"])!=RATE or audio["channels"]!=2:
        raise RuntimeError("Unexpected sound format")
    if results["min_100ms_interior_dbfs"]< -70:
        raise RuntimeError("Silence within the picture")
    if abs(float(audio["duration"])-seconds)>.076 or max(peak)>=.999 or min(rms)<.007:
        raise RuntimeError("Audio too short, too quiet, or clipped")
    if min(row["correlation"] for row in probes)<.69 or max(abs(row["delay_ms"]) for row in probes)>41.67:
        raise RuntimeError("Audio differs from the authored sound or is displaced by over one picture frame")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("movie",type=Path)
    parser.add_argument("--first",type=int,default=0)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--master",type=Path,default=ROOT/"Work"/"Sound"/"LastTrainMix.wav")
    args=parser.parse_args()
    inspect(args.movie,args.out or args.movie.with_suffix(".sound.json"),args.master,args.first)
