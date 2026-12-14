"""Check the original Blender, texture and mixer outputs against the saved UE packages."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import struct
import wave
import numpy as np
from PIL import Image
from surfaces import MATERIALS

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "Work"
CONTENT = ROOT / "Content" / "Astra"
CORNER = np.dtype([("point","<u4"), ("normal","<f4",(3,)), ("uv","<f4",(2,)), ("rgba","u1",(4,))])
FACE = np.dtype([("material","u1"), ("corners",CORNER,(3,))])


def mesh(path):
    def identifier(f):
        length = f.read(1)[0]
        return f.read(length).decode("ascii")

    with path.open("rb") as src:
        assert src.read(4)==b"AST1" and identifier(src)==path.stem, path
        vertices,triangles,nslots,scale,nanite=struct.unpack("<IIIfB",src.read(17))
        assert vertices>=3 and triangles and nslots and math.isfinite(scale) and scale>=0, path
        assert nanite in (0,1), path
        slots=[identifier(src) for _ in range(nslots)]
        assert all(k in MATERIALS for k in slots), (path,slots)
        positions=np.fromfile(src,dtype=("<f4",(3,)),count=vertices)
        faces=np.fromfile(src,dtype=FACE,count=triangles)
        assert len(faces)==triangles and len(positions)==vertices and not src.read(1), path
        assert np.isfinite(positions).all() and faces["material"].max()<nslots, path
        data=faces["corners"]
        assert data["point"].max()<vertices and np.isfinite(data["normal"]).all(), path
        assert np.isfinite(data["uv"]).all(), path
    return vertices,triangles,nanite


def manifest(directory):
    checks={}
    for name,glob in (("Kit","*.astra"),("Studio","*.png"),("Art","*.png"),("Sound","*.wav")):
        files=sorted((directory/name).glob(glob))
        assert files, (directory,name)
        for path in files:
            checks[name+"/"+path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    return checks


def inspect(compare=None):
    sources=manifest(WORK)
    names={}
    for folder,pattern in (("Kit","*.astra"),("Art","T_*.png"),("Sound","*.wav")):
        names[folder]={p.stem for p in (WORK/folder).glob(pattern)}
        saved={p.stem for p in (CONTENT/folder).glob("*.uasset")}
        assert saved==names[folder], (folder,sorted(saved^names[folder]))
    saved={p.stem for p in (CONTENT/"Surface").glob("M_*.uasset")}
    assert saved==set(MATERIALS), sorted(saved^set(MATERIALS))
    for name,(_,maps,_) in MATERIALS.items():
        assert set(maps)<=names["Art"], (name,set(maps)-names["Art"])
    sizes=[mesh(p) for p in (WORK/"Kit").glob("*.astra")]
    studio=sorted((WORK/"Studio").glob("product-*.png"))
    assert len(studio)==6
    for path in studio+list((WORK/"Art").glob("T_*.png")):
        with Image.open(path) as image:
            image.load()
            assert image.format=="PNG" and max(image.size)>1, path
    for path in (WORK/"Sound").glob("*.wav"):
        with wave.open(str(path),"rb") as w:
            assert w.getframerate()==48000 and w.getsampwidth()==2, path
            if path.stem=="LastTrainMix":
                assert w.getnchannels()==2 and w.getnframes()==48000*60, path
            samples=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2")
            assert len(samples)==w.getnframes()*w.getnchannels() and np.any(samples), path
    assert "LastTrainMix" in names["Sound"]
    report={
        "kits":len(sizes), "source_vertices":sum(r[0] for r in sizes),
        "source_triangles":sum(r[1] for r in sizes), "nanite_requests":sum(r[2] for r in sizes),
        "materials":len(MATERIALS), "texture_atlases":len(names["Art"]),
        "studio_renders":len(studio), "pcm_tracks":len(names["Sound"]),
        "files":len(sources),
        "manifest_sha256":hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest(),
    }
    if compare:
        reference=manifest(compare)
        report["changed"]=[k for k in sorted(set(reference)|set(sources)) if sources.get(k)!=reference.get(k)]
        report["matched"]=len([k for k in sources if sources[k]==reference.get(k)])
    (WORK/"source-hashes.json").write_text(json.dumps(sources,indent=2)+"\n",encoding="utf-8")
    (WORK/"source-audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--compare",type=Path,help="Earlier folder containing Art, Studio, Kit and Sound")
    inspect(parser.parse_args().compare)
