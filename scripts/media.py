# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Useful User Manuals: diagram redraws and narrated (audio) manuals.

    uv run scripts/media.py redraw  <image> --labels "Filter" "Spray arm" --out out.png
                                    [--note "what the drawing shows"] [--seed 7] [--endpoint E]
    uv run scripts/media.py narrate <script.md> <outdir> [--dry-run]
    uv run scripts/media.py verify  <script.md> <outdir>      # Whisper check for dropped text

Settings come from the environment first, then from the user's overlay `profile.env`
(found at $USEFUL_USER_MANUALS_HOME, $CLAUDE_USER_DATA/useful-user-manuals/, or
~/.claude-user-data/useful-user-manuals/). Keys:

    FAL_KEY                 needed for redraw, and for narrate on the default TTS route
    UUM_DIAGRAM_ENDPOINT    fal image-edit endpoint (default google/nano-banana-2.1/edit)
    UUM_TTS_COMMAND         your own TTS: a shell command with {text} and {out} (a .wav path).
                            Unset = fal Kokoro.
    UUM_TTS_ENDPOINT        fal TTS endpoint (default fal-ai/kokoro/american-english)
    UUM_TTS_VOICE           voice for the fal route (default af_heart)
    UUM_TTS_MAX_WORDS       longest chunk sent to TTS in one call (default 60)
    UUM_TTS_TEMPO           playback speed, pitch kept (default 1.0; 0.85 is slower)

A narration script is markdown: each `## Heading` starts a track, the paragraphs under it
are spoken. Lines starting with `>` or `<!--` are notes and are not spoken.

Needs ffmpeg for narrate. Stdlib only otherwise.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

PLUGIN = "useful-user-manuals"


# ---------------------------------------------------------------- settings

def overlay_dir() -> Path | None:
    cands = []
    if os.environ.get("USEFUL_USER_MANUALS_HOME"):
        cands.append(Path(os.environ["USEFUL_USER_MANUALS_HOME"]))
    if os.environ.get("CLAUDE_USER_DATA"):
        cands.append(Path(os.environ["CLAUDE_USER_DATA"]) / PLUGIN)
    cands.append(Path.home() / ".claude-user-data" / PLUGIN)
    for c in cands:
        if c.expanduser().is_dir():
            return c.expanduser()
    return None


def load_settings() -> dict[str, str]:
    s: dict[str, str] = {}
    d = overlay_dir()
    if d and (d / "profile.env").is_file():
        for line in (d / "profile.env").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            s[k.strip()] = os.path.expanduser(v)
    for k, v in os.environ.items():
        if k.startswith("UUM_") or k == "FAL_KEY":
            s[k] = v
    return s


# ---------------------------------------------------------------- fal

def fal_run(endpoint: str, args: dict, key: str, timeout: int = 300) -> dict:
    hdr = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
    req = urllib.request.Request(f"https://queue.fal.run/{endpoint}",
                                 data=json.dumps(args).encode(), headers=hdr)
    sub = json.load(urllib.request.urlopen(req, timeout=60))
    if "status_url" not in sub:
        sys.exit(f"fal refused the job: {json.dumps(sub)[:400]}")
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = json.load(urllib.request.urlopen(
            urllib.request.Request(sub["status_url"], headers=hdr), timeout=60))
        if st.get("status") == "COMPLETED":
            return json.load(urllib.request.urlopen(
                urllib.request.Request(sub["response_url"], headers=hdr), timeout=60))
        time.sleep(2)
    sys.exit(f"fal job timed out after {timeout}s: {sub['status_url']}")


def download(url: str, out: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "useful-user-manuals"})
    out.write_bytes(urllib.request.urlopen(req, timeout=120).read())


# ---------------------------------------------------------------- redraw

def cmd_redraw(a, s):
    key = s.get("FAL_KEY") or sys.exit("FAL_KEY is not set")
    endpoint = a.endpoint or s.get("UUM_DIAGRAM_ENDPOINT", "google/nano-banana-2.1/edit")
    img = Path(a.image)
    mime = mimetypes.guess_type(img.name)[0] or "image/png"
    uri = f"data:{mime};base64," + base64.b64encode(img.read_bytes()).decode()
    labels = "; ".join(f'"{l}"' for l in a.labels)
    prompt = (
        "Redraw this product-manual illustration as a clean, high-contrast black line drawing on "
        "a white background. Keep exactly the same viewpoint, parts, arrows and proportions. "
        "Do not add, remove or invent any part, button, marking or text. "
        + (f"The drawing shows: {a.note}. " if a.note else "")
        + (f"Add exactly these English callout labels with thin leader lines, and no other text: {labels}. "
           if a.labels else "Remove all text. ")
        + "Keep every label fully inside the frame. Flat technical-manual style."
    )
    res = fal_run(endpoint, {"prompt": prompt, "image_urls": [uri], "seed": a.seed,
                             "resolution": "1K"}, key)
    url = (res.get("images") or [{}])[0].get("url") or sys.exit(f"no image: {json.dumps(res)[:300]}")
    out = Path(a.out)
    download(url, out)
    side = out.with_suffix(".json")
    side.write_text(json.dumps({"source_image": str(img), "endpoint": endpoint, "seed": a.seed,
                                "prompt": prompt, "generated": time.strftime("%Y-%m-%d")}, indent=2))
    print(json.dumps({"out": str(out), "sidecar": str(side), "endpoint": endpoint}))


# ---------------------------------------------------------------- narrate

def parse_script(text: str) -> list[tuple[str, str]]:
    tracks, title, buf = [], None, []
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    for line in text.splitlines():
        if line.startswith("## "):
            if title is not None:
                tracks.append((title, " ".join(buf).strip()))
            title, buf = line[3:].strip(), []
        elif line.startswith("#") or line.lstrip().startswith(">"):
            continue
        elif title is not None:
            buf.append(line.strip())
    if title is not None:
        tracks.append((title, " ".join(buf).strip()))
    return [(t, re.sub(r"\s+", " ", b)) for t, b in tracks if b]


def chunks(text: str, max_words: int) -> list[str]:
    sents = re.split(r"(?<=[.!?])\s+", text)
    out, cur = [], []
    for s in sents:
        w = s.split()
        if len(w) > max_words:  # one long sentence: split at commas, then hard
            parts = re.split(r"(?<=[,;:])\s+", s)
            for p in parts:
                pw = p.split()
                while len(pw) > max_words:
                    out.append(" ".join(pw[:max_words]))
                    pw = pw[max_words:]
                if pw:
                    if cur and len(cur) + len(pw) > max_words:
                        out.append(" ".join(cur)); cur = []
                    cur += pw
            continue
        if cur and len(cur) + len(w) > max_words:
            out.append(" ".join(cur)); cur = []
        cur += w
    if cur:
        out.append(" ".join(cur))
    return out


def tts(text: str, out_wav: Path, s: dict) -> None:
    cmd = s.get("UUM_TTS_COMMAND")
    if cmd:
        full = cmd.replace("{text}", shlex.quote(text)).replace("{out}", shlex.quote(str(out_wav)))
        r = subprocess.run(full, shell=True, capture_output=True, text=True)
        if r.returncode or not out_wav.exists():
            sys.exit(f"UUM_TTS_COMMAND failed ({r.returncode}): {r.stderr[-600:]}")
        return
    key = s.get("FAL_KEY") or sys.exit("FAL_KEY is not set and UUM_TTS_COMMAND is empty")
    ep = s.get("UUM_TTS_ENDPOINT", "fal-ai/kokoro/american-english")
    res = fal_run(ep, {"prompt": text, "voice": s.get("UUM_TTS_VOICE", "af_heart")}, key)
    url = (res.get("audio") or {}).get("url") or sys.exit(f"no audio: {json.dumps(res)[:300]}")
    tmp = out_wav.with_suffix(".src")
    download(url, tmp)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), str(out_wav)], check=True)
    tmp.unlink()


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48] or "track"


def duration(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0), 1)


def cmd_narrate(a, s):
    tracks = parse_script(Path(a.script).read_text())
    if not tracks:
        sys.exit("no tracks: the script needs '## Track title' headings with text under them")
    maxw = int(s.get("UUM_TTS_MAX_WORDS", "60"))
    tempo = float(s.get("UUM_TTS_TEMPO", "1.0"))
    plan = [{"n": i + 1, "title": t, "words": len(b.split()), "chunks": chunks(b, maxw)}
            for i, (t, b) in enumerate(tracks)]
    chars = sum(len(c) for p in plan for c in p["chunks"])
    route = "command" if s.get("UUM_TTS_COMMAND") else s.get("UUM_TTS_ENDPOINT", "fal-ai/kokoro/american-english")
    if a.dry_run:
        print(json.dumps({"route": route, "tracks": len(plan), "chunks": sum(len(p["chunks"]) for p in plan),
                          "characters": chars, "max_words": maxw, "tempo": tempo,
                          "plan": [{k: p[k] for k in ("n", "title", "words")} | {"chunks": len(p["chunks"])}
                                   for p in plan]}, indent=2))
        return
    outdir = Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="uum-audio-"))
    gap = work / "gap.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "anullsrc=r=24000:cl=mono", "-t", "0.35", str(gap)], check=True)
    made = []
    for p in plan:
        parts = []
        for j, c in enumerate(p["chunks"]):
            w = work / f"{p['n']:02d}-{j:02d}.wav"
            tts(c, w, s)
            parts += [w, gap]
        lst = work / f"{p['n']:02d}.txt"
        lst.write_text("".join(f"file '{x}'\n" for x in parts[:-1]))
        mp3 = outdir / f"{p['n']:02d}-{slug(p['title'])}.mp3"
        filt = f"aresample=24000,atempo={tempo},loudnorm=I=-16:TP=-1.5:LRA=11" if tempo != 1.0 \
            else "aresample=24000,loudnorm=I=-16:TP=-1.5:LRA=11"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-af", filt, "-ac", "1", "-b:a", "96k",
                        "-metadata", f"title={p['n']:02d} {p['title']}", "-metadata", f"track={p['n']}",
                        str(mp3)], check=True)
        made.append({"n": p["n"], "title": p["title"], "file": mp3.name, "seconds": duration(mp3),
                     "chunks": len(p["chunks"])})
    (outdir / "playlist.m3u").write_text("#EXTM3U\n" + "".join(
        f"#EXTINF:{int(m['seconds'])},{m['title']}\n{m['file']}\n" for m in made))
    (outdir / "tracks.json").write_text(json.dumps({"route": route, "tempo": tempo, "tracks": made}, indent=2))
    print(json.dumps({"outdir": str(outdir), "route": route, "tracks": made,
                      "total_seconds": round(sum(m["seconds"] for m in made), 1)}, indent=2))


def words(t: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", t.lower().replace("-", ""))


def cmd_verify(a, s):
    """Transcribe each rendered track and report how much of the script made it into the audio."""
    key = s.get("FAL_KEY") or sys.exit("FAL_KEY is not set")
    tracks = parse_script(Path(a.script).read_text())
    meta = json.loads((Path(a.outdir) / "tracks.json").read_text())["tracks"]
    rows = []
    for m, (title, body) in zip(meta, tracks):
        mp3 = Path(a.outdir) / m["file"]
        uri = "data:audio/mpeg;base64," + base64.b64encode(mp3.read_bytes()).decode()
        text = fal_run("fal-ai/whisper", {"audio_url": uri, "task": "transcribe", "language": "en"}, key).get("text", "")
        want, got = words(body), set(words(text))
        missing = [w for w in want if w not in got]
        recall = round(1 - len(missing) / max(len(want), 1), 3)
        tail_ok = all(w in got for w in want[-4:])
        rows.append({"n": m["n"], "title": title, "recall": recall, "last_words_present": tail_ok,
                     "missing": missing[:15], "transcript": text.strip()})
    bad = [r["n"] for r in rows if r["recall"] < 0.9 or not r["last_words_present"]]
    print(json.dumps({"tracks": rows, "rerender": bad}, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("redraw", help="redraw a manual diagram cleanly, with English labels")
    r.add_argument("image"); r.add_argument("--out", required=True)
    r.add_argument("--labels", nargs="*", default=[])
    r.add_argument("--note", default="")
    r.add_argument("--seed", type=int, default=7)
    r.add_argument("--endpoint")
    n = sp.add_parser("narrate", help="render a narration script to one mp3 per track")
    n.add_argument("script"); n.add_argument("outdir", nargs="?", default="audio")
    n.add_argument("--dry-run", action="store_true", help="show tracks, chunks and characters; render nothing")
    v = sp.add_parser("verify", help="transcribe rendered tracks (fal Whisper) and flag dropped text")
    v.add_argument("script"); v.add_argument("outdir", nargs="?", default="audio")
    a = ap.parse_args()
    s = load_settings()
    {"redraw": cmd_redraw, "narrate": cmd_narrate, "verify": cmd_verify}[a.cmd](a, s)


if __name__ == "__main__":
    main()
