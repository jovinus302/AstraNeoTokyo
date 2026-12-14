"""Check the original workstation delivery. Reads local outputs and never launches the game."""
import csv
import hashlib
import json
import math
import re
import statistics
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/measurements/DDelivery.json"


def require(ok, path, expected):
    if not ok:
        raise ValueError(f"{path.relative_to(ROOT)}: {expected}")


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def package(directory):
    # Sorted UTF-8 paths relative to Windows/ and NUL separators make this
    # independent of install location, file enumeration order and timestamps.
    entries = {}
    total = 0
    for path in directory.rglob("*"):
        rel = path.relative_to(directory)
        if not path.is_file() or rel.parts[:2] in (("Astra", "Saved"), ("Engine", "Saved")):
            continue
        entries[rel.as_posix()] = digest(path)
        total += path.stat().st_size
    for part in ("Astra.exe", "Astra/Binaries/Win64/Astra.exe", "Astra/Content/Paks/Astra-Windows.ucas"):
        require(part in entries, directory, f"missing {part}")
    tree = hashlib.sha256()
    for key in sorted(entries):
        tree.update(key.encode("utf-8") + b"\0" + bytes.fromhex(entries[key]))
    return entries, {"files": len(entries), "bytes": total, "tree_sha256": tree.hexdigest()}


def video(path, movie=False):
    # Count decoded frames. The MP4 header count alone misses truncated media.
    args = ["ffprobe", "-v", "error", "-threads", "4", "-count_frames", "-show_streams",
            "-of", "json", str(path)]
    probe = subprocess.run(args, capture_output=True, check=True)
    require(not probe.stderr.strip(), path, probe.stderr.decode(errors="replace"))
    streams = json.loads(probe.stdout)["streams"]
    picture = [s for s in streams if s["codec_type"] == "video"]
    require(len(picture) == 1, path, "expected one video stream")
    p = picture[0]
    frames = 1440 if movie else 96
    size = (3840, 2160) if movie else (1920, 1080)
    require((p["width"], p["height"]) == size, path, f"expected {size}")
    require(p["codec_name"] == "h264" and int(p["nb_read_frames"]) == frames, path, f"expected {frames} H.264 frames")
    require(Fraction(p["r_frame_rate"]) == 24 and abs(float(p["duration"]) - frames / 24) < .002,
            path, "unexpected rate or duration")
    if movie:
        audio = [s for s in streams if s["codec_type"] == "audio"]
        require(len(audio) == 1 and audio[0]["codec_name"] == "aac" and audio[0]["channels"] == 2
                and int(audio[0]["sample_rate"]) == 48000 and abs(float(audio[0]["duration"]) - 60.) < .076,
                path, "missing or incomplete stereo 48 kHz AAC")
    else:
        still = path.with_suffix(".png")
        with Image.open(still) as im:
            require(im.size == size, still, f"expected {size}")
            im.verify()
        with path.with_suffix(".csv").open(newline="", encoding="utf-8") as src:
            rows = [int(row["frame"]) for row in csv.DictReader(src)]
        require(rows == list(range(frames)), path, "incomplete frame diagnostics")
    return {"frames": frames, "bytes": path.stat().st_size, "sha256": digest(path)}


def flight(folder, name, seconds):
    """Independently recompute the release measurements from the published rows."""
    summary = folder / f"{name}.json"
    report = json.loads(summary.read_text(encoding="utf-8"))
    path = folder / f"{name}-frames.csv"
    frames, elapsed, peak = [], 0., 0.
    with path.open(newline="", encoding="utf-8") as src:
        for i, row in enumerate(csv.DictReader(src)):
            ms = float(row["FrameTime"])
            elapsed += ms
            require(int(row["index"]) == i and ms > 0 and abs(float(row["end_ms"]) - elapsed) < .0001,
                    path, f"bad timing at row {i}")
            frames.append(ms)
            peak = max(peak, float(row["GPUMem/LocalUsedMB"]))
    require(len(frames) == report["frames"] and abs(elapsed / 1000 - seconds) < .45, path, "incomplete flight")
    tail = math.ceil(len(frames) / 100)
    mean = statistics.fmean(frames)
    low = statistics.fmean(sorted(frames, reverse=True)[:tail])
    p99 = statistics.quantiles(frames, n=100, method="inclusive")[-1]
    board = folder / f"{name}-board.csv"
    with board.open(newline="", encoding="utf-8") as src:
        memory = [int(r[1]) for r in csv.reader(src) if len(r) == 5 and r[1].strip().isdigit()]
    require(memory and len(memory) == report["board_samples"], board, "missing board readings")
    for key, value in [("slowest_frames", tail), ("over_33", sum(v > 1000 / 30 for v in frames)),
                       ("initial_board_MiB", memory[0]), ("peak_board_MiB", max(memory))]:
        require(report[key] == value, summary, f"incorrect {key}")
    for key, value, places in [("milliseconds", elapsed, 2), ("avg", mean, 3), ("avg_fps", 1000 / mean, 2),
                               ("low_mean", low, 3), ("low_fps", 1000 / low, 2), ("worst_ms", max(frames), 3),
                               ("p99", p99, 3), ("peak_process_MiB", peak, 2)]:
        require(abs(report[key] - value) <= .50001 * 10 ** -places, summary, f"incorrect {key}")


def links(creating_inventory):
    for doc in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for link in re.findall(r"\]\(([^) ]+)", doc.read_text(encoding="utf-8")):
            target = link.partition("#")[0]
            if target and "://" not in target:
                path = (doc.parent / target).resolve()
                if creating_inventory and path == MANIFEST:
                    continue  # The README links to the file being produced.
                require(path.is_file(), doc, f"unresolved link to {link}")


def inspect(creating_inventory=False):
    inventory = {"windows": {}, "media": {}}
    for stage in "abcd":
        tag = f"m-{stage}"
        archive = ROOT / "Builds/Milestones" / tag / "Windows"
        files, summary = package(archive)
        inventory["windows"][tag] = summary
        if stage == "d":
            active = ROOT / "Builds/Windows"
            live, _ = package(active)
            for name in sorted(set(files) | set(live)):
                require(files.get(name) == live.get(name), active, f"differs from {tag} at {name}")
        for camera in ("before-street", "before-air", "street", "air"):
            clip = ROOT / "docs/checks" / stage / f"{camera}.mp4"
            inventory["media"][clip.relative_to(ROOT).as_posix()] = video(clip)
    movie = "Movies/Astra_RainLine.mp4"
    inventory["media"][movie] = video(ROOT / movie, movie=True)
    for name, seconds in (("DTag", 45), ("DMax", 45), ("DSustain", 360)):
        flight(MANIFEST.parent, name, seconds)
    links(creating_inventory)
    return inventory


if __name__ == "__main__":
    creating = sys.argv[1:] == ["--inventory"]
    result = inspect(creating)
    if creating:
        print(json.dumps(result, indent=2))
    else:
        expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for group in result:
            for name, item in result[group].items():
                require(expected[group].get(name) == item, MANIFEST, f"mismatch at {name}")
        require(result == expected, MANIFEST, "unexpected inventory entries")
        print("Verified four archived builds, active Windows package, 16 clips, 4K film, three flights and local links.")
