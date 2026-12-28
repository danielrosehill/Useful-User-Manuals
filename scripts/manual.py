# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdf>=4"]
# ///
"""Useful User Manuals: helper for fetching, mapping, trimming and stamping manuals.

Run with uv (pulls pypdf on the fly):

    uv run scripts/manual.py fetch   <url> <workdir> [--product NAME]
    uv run scripts/manual.py map     <workdir> [--ocr auto|always|never] [--ocr-langs eng+deu]
    uv run scripts/manual.py extract <workdir> --pages 1-4,9 --out trimmed.pdf [--title T] [--generator G]
    uv run scripts/manual.py cover   <workdir> --title T --out cover.pdf [--generator G]
    uv run scripts/manual.py combine --part LABEL WORKDIR PAGES [--part ...] --title T --out all.pdf [--fit a4]
    uv run scripts/manual.py render  <file.typ> --out guide.pdf

Workdir layout (one per product):
    <workdir>/original.pdf     the untouched source manual
    <workdir>/source.json      url, retrieved_at, sha256, pages, product
    <workdir>/map.json         per-page language, size, OCR flag and section hints
    <workdir>/pages/NNN.txt    per-page text (from the PDF text layer or OCR)

External tools used when present: pdftotext (poppler) for better text, pdftoppm + tesseract
for OCR, typst for rendering. Only pypdf is required for fetch/extract.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from collections import Counter
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN_ROOT / "templates"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/130.0 Safari/537.36")

# --- language detection ---------------------------------------------------------------
# Distinctive stopwords only (no "a", "de", "la", "en"...) so related languages don't bleed
# into each other. Detection runs per line: manuals often interleave languages line by line
# on the same page, which page-level scoring hides.
STOPWORDS = {
    "en": "the and you your with this that are from will should when".split(),
    "de": "der die das und ist nicht sie mit eine ihr wird werden oder auf auch".split(),
    "fr": "les est vous une pour pas dans avec votre sur sont être cette".split(),
    "es": "el los las que es una para con por su del se puede este".split(),
    "it": "il gli che è una per con non della sono questo può".split(),
    "nl": "het een van niet dat met voor zijn uw wordt worden kan".split(),
    "pt": "os uma para com não do da em seu você pode este".split(),
    "pl": "nie się jest że oraz lub przez może należy".split(),
    "sv": "och att det som är för med inte till kan".split(),
    "da": "og det er til med for ikke af den som kan".split(),
    "fi": "ja on ei että tai kun jos ovat tämä".split(),
    "cs": "je se na že pro není jako nebo může".split(),
    "tr": "ve bir bu için ile değil olarak veya".split(),
}
SCRIPTS = [
    ("ru/uk/bg (Cyrillic)", r"[\u0400-\u04FF]"),
    ("el", r"[\u0370-\u03FF]"),
    ("ar", r"[\u0600-\u06FF]"),
    ("he", r"[\u0590-\u05FF]"),
    ("th", r"[\u0E00-\u0E7F]"),
    ("ko", r"[\uAC00-\uD7AF]"),
    ("ja", r"[\u3040-\u30FF]"),
    ("zh", r"[\u4E00-\u9FFF]"),
]
STOPSETS = {k: set(v) for k, v in STOPWORDS.items()}
# section hints, multilingual; matched case-insensitively against page text
SECTION_HINTS = {
    "warranty": r"warrant|garantie|garantía|garanzia|gewährleistung|garantia|guarantee",
    "safety": r"safety|sicherheit|sécurité|seguridad|sicurezza|veiligheid|warning|caution|danger",
    "regulatory": r"\bFCC\b|\bCE\b|\bWEEE\b|RoHS|declaration of conformity|konformität|"
                  r"conformité|IC:|ISED|\bUKCA\b|regulatory|compliance|disposal",
    "contents": r"table of contents|contents|inhalt|sommaire|índice|indice",
    "troubleshooting": r"troubleshoot|faq|problem|fehlerbehebung|dépannage|solución de problemas",
}


def line_language(line: str) -> str | None:
    for name, rx in SCRIPTS:
        if len(re.findall(rx, line)) >= 3:
            return name
    words = re.findall(r"[^\W\d_]+", line.lower())
    if len(words) < 4:
        return None
    best, hits = None, 0
    for lang, s in STOPSETS.items():
        h = sum(1 for w in words if w in s)
        if h > hits:
            best, hits = lang, h
    return best if hits >= 2 else None


def detect_languages(text: str) -> list[tuple[str, float]]:
    """Share of classifiable lines per language, sorted; languages under 5% are dropped."""
    counts = Counter(l for l in (line_language(x) for x in text.splitlines()) if l)
    total = sum(counts.values())
    if not total:
        return []
    return [(k, round(v / total, 2)) for k, v in counts.most_common() if v / total >= 0.05]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_source(workdir: Path) -> dict:
    p = workdir / "source.json"
    return json.loads(p.read_text()) if p.exists() else {}


# --- fetch -------------------------------------------------------------------------------
def cmd_fetch(a) -> int:
    from pypdf import PdfReader

    workdir = Path(a.workdir).expanduser()
    workdir.mkdir(parents=True, exist_ok=True)
    dest = workdir / "original.pdf"
    if a.url.startswith(("http://", "https://")):
        req = urllib.request.Request(a.url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
        except Exception as e:  # 403 bot walls, 404s, timeouts
            dest.unlink(missing_ok=True)
            print(json.dumps({"ok": False, "error": str(e), "url": a.url,
                              "next": "try another source, or open it in a real browser and capture the PDF's direct URL"}))
            return 2
        source_url = a.url
    else:  # a local file the user already has
        shutil.copyfile(Path(a.url).expanduser(), dest)
        source_url = a.source_url or ""
    head = dest.read_bytes()[:1024]
    if not head.lstrip().startswith(b"%PDF"):
        kind = "HTML (likely a bot-check or a viewer page)" if b"<html" in head.lower() or b"<!doctype" in head.lower() else "not a PDF"
        dest.unlink()
        print(json.dumps({"ok": False, "error": f"download is {kind}", "url": a.url,
                          "next": "open the page in a real browser and capture the PDF's direct URL"}))
        return 2
    pages = len(PdfReader(str(dest)).pages)
    meta = {
        "product": a.product or "",
        "source_url": source_url,
        "retrieved_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256(dest),
        "pages": pages,
        "bytes": dest.stat().st_size,
        "original": "original.pdf",
    }
    (workdir / "source.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"ok": True, **meta}))
    return 0


# --- map ---------------------------------------------------------------------------------
def page_text_pdftotext(pdf: Path, n: int) -> str | None:
    if not shutil.which("pdftotext"):
        return None
    r = subprocess.run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(pdf), "-"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def page_text_ocr(pdf: Path, n: int, langs: str) -> str | None:
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        return None
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "p"
        subprocess.run(["pdftoppm", "-r", "300", "-f", str(n), "-l", str(n), "-png", str(pdf), str(base)],
                       check=True, capture_output=True)
        imgs = sorted(Path(td).glob("p*.png"))
        if not imgs:
            return None
        r = subprocess.run(["tesseract", str(imgs[0]), "-", "-l", langs], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None


def cmd_map(a) -> int:
    from pypdf import PdfReader

    workdir = Path(a.workdir).expanduser()
    pdf = workdir / "original.pdf"
    reader = PdfReader(str(pdf))
    pages_dir = workdir / "pages"
    pages_dir.mkdir(exist_ok=True)
    out = []
    for i, page in enumerate(reader.pages, start=1):
        text = page_text_pdftotext(pdf, i)
        if text is None:
            text = page.extract_text() or ""
        ocr = False
        if a.ocr == "always" or (a.ocr == "auto" and len(text.strip()) < 80):
            o = page_text_ocr(pdf, i, a.ocr_langs)
            if o is not None:
                text, ocr = o, True
        (pages_dir / f"{i:03d}.txt").write_text(text)
        box = page.mediabox
        w_mm, h_mm = float(box.width) / 72 * 25.4, float(box.height) / 72 * 25.4
        langs = detect_languages(text)
        hints = [k for k, rx in SECTION_HINTS.items() if re.search(rx, text, re.I)]
        headings = [l.strip() for l in text.splitlines()
                    if 3 < len(l.strip()) < 60 and not l.strip().endswith((".", ",", ";"))
                    and (l.strip().isupper() or l.strip().istitle())][:8]
        out.append({
            "page": i, "chars": len(text.strip()), "ocr": ocr,
            "size_mm": [round(w_mm), round(h_mm)],
            "languages": langs,
            "multilingual_page": len(langs) > 1 and langs[1][1] >= 0.1,
            "hints": hints, "headings": headings,
        })
    summary = {
        "pages": len(out),
        "languages": dict(Counter(l[0][0] for l in (p["languages"] for p in out) if l)),
        "pages_without_text": [p["page"] for p in out if p["chars"] < 80],
        "multilingual_pages": [p["page"] for p in out if p["multilingual_page"]],
        "oversized_pages": [p["page"] for p in out if max(p["size_mm"]) > 320],
    }
    result = {"source": load_source(workdir), "summary": summary, "pages": out}
    (workdir / "map.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


# --- cover, render, extract --------------------------------------------------------------
def typst_compile(typ: Path, out: Path, inputs: dict[str, str]) -> None:
    if not shutil.which("typst"):
        sys.exit("typst not found: install from https://typst.app (or `cargo install typst-cli`)")
    cmd = ["typst", "compile", "--root", "/", str(typ), str(out)]
    for k, v in inputs.items():
        cmd[2:2] = ["--input", f"{k}={v}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr)


def cover_inputs(workdir: Path, a) -> dict[str, str]:
    src = load_source(workdir)
    return {
        "title": a.title or f"{src.get('product', 'Manual')} (trimmed)",
        "product": src.get("product", ""),
        "source_url": src.get("source_url", ""),
        "sha256": src.get("sha256", ""),
        "retrieved": src.get("retrieved_at", "")[:10],
        "generator": a.generator,
        "date": dt.date.today().isoformat(),
        "kept": getattr(a, "pages", "") or "",
        "note": getattr(a, "note", "") or "",
    }


def cmd_cover(a) -> int:
    workdir = Path(a.workdir).expanduser()
    typst_compile(TEMPLATES / "cover.typ", Path(a.out).expanduser(), cover_inputs(workdir, a))
    print(json.dumps({"ok": True, "out": str(Path(a.out).expanduser())}))
    return 0


def parse_ranges(spec: str, n: int) -> list[int]:
    pages: list[int] = []
    for part in spec.replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            pages.extend(range(int(lo), (int(hi) if hi else n) + 1))
        else:
            pages.append(int(part))
    bad = [p for p in pages if p < 1 or p > n]
    if bad:
        sys.exit(f"pages out of range 1-{n}: {bad}")
    return pages


def cmd_extract(a) -> int:
    from pypdf import PdfReader, PdfWriter

    workdir = Path(a.workdir).expanduser()
    reader = PdfReader(str(workdir / "original.pdf"))
    keep = parse_ranges(a.pages, len(reader.pages))
    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    if not a.no_cover:
        with tempfile.TemporaryDirectory() as td:
            cov = Path(td) / "cover.pdf"
            typst_compile(TEMPLATES / "cover.typ", cov, cover_inputs(workdir, a))
            for p in PdfReader(str(cov)).pages:
                writer.add_page(p)
    for p in keep:
        writer.add_page(reader.pages[p - 1])
    src = load_source(workdir)
    writer.add_metadata({
        "/Title": a.title or f"{src.get('product', 'Manual')} (trimmed)",
        "/Creator": f"{a.generator} via Useful User Manuals",
        "/Subject": f"Page selection {a.pages} from {src.get('source_url') or 'original manual'}",
    })
    with open(out, "wb") as f:
        writer.write(f)
    print(json.dumps({"ok": True, "out": str(out), "kept_pages": keep, "total_pages": len(writer.pages)}))
    return 0


PAPER = {"a4": (595.28, 841.89), "letter": (612.0, 792.0)}


def add_fitted(writer, page, paper: str) -> None:
    """Add the page scaled and centred on `paper`, turned to match the page's orientation.

    Merges onto a blank page already owned by the writer: pypdf 7 refuses to transform
    pages that still belong to a reader. The merge clips to the trim box, so set that to the
    crop box to hide printer's marks without cutting visible content.
    """
    from pypdf import Transformation

    box = page.cropbox
    left, bottom, w, h = (float(x) for x in (box.left, box.bottom, box.width, box.height))
    rot = page.rotation % 360
    page.trimbox = box
    t = Transformation().translate(-left, -bottom).rotate(-rot)
    t = t.translate(*{0: (0, 0), 90: (0, w), 180: (w, h), 270: (h, 0)}[rot])
    if rot in (90, 270):
        w, h = h, w
    pw, ph = PAPER[paper]
    if w > h:
        pw, ph = ph, pw
    s = min(pw / w, ph / h)
    t = t.scale(s).translate((pw - w * s) / 2, (ph - h * s) / 2)
    writer.add_blank_page(width=pw, height=ph).merge_transformed_page(page, t)


def copy_outline(reader, writer, items, index_of: dict[int, int], parent) -> None:
    """Copy source bookmarks that point at kept pages; children of a dropped one move up."""
    last = parent
    for it in items:
        if isinstance(it, list):
            copy_outline(reader, writer, it, index_of, last)
            continue
        try:
            n = reader.get_destination_page_number(it)
        except Exception:  # broken or external destinations are common in vendor PDFs
            n = None
        last = parent
        if n in index_of:
            last = writer.add_outline_item(title=str(it.title), page_number=index_of[n], parent=parent)


def cmd_combine(a) -> int:
    from pypdf import PdfReader, PdfWriter

    parts = []
    for label, wd, spec in a.part:
        workdir = Path(wd).expanduser()
        reader = PdfReader(str(workdir / "original.pdf"))
        n = len(reader.pages)
        keep = list(range(1, n + 1)) if spec == "all" else parse_ranges(spec, n)
        if not keep:
            sys.exit(f"no pages selected for {label!r}")
        parts.append({"label": label, "reader": reader, "keep": keep,
                      "kept": f"all {n}" if spec == "all" else f"{spec} of {n}",
                      "src": load_source(workdir)})

    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    with tempfile.TemporaryDirectory() as td:
        cov = Path(td) / "cover.pdf"
        cover_len = 1
        while True:  # start pages depend on the cover's own length
            start = cover_len + 1
            for p in parts:
                p["start"] = start
                start += len(p["keep"])
            data = {"title": a.title, "product": a.product, "generator": a.generator,
                    "date": dt.date.today().isoformat(), "note": a.note,
                    "parts": [{"label": p["label"], "start": p["start"], "pages": len(p["keep"]),
                               "kept": p["kept"], "source_url": p["src"].get("source_url", ""),
                               "retrieved": p["src"].get("retrieved_at", "")[:10],
                               "sha256": p["src"].get("sha256", "")} for p in parts]}
            typst_compile(TEMPLATES / "combined.typ", cov, {"data": json.dumps(data)})
            got = len(PdfReader(str(cov)).pages)
            if got <= cover_len:
                break
            cover_len = got
        for pg in PdfReader(str(cov)).pages:
            writer.add_page(pg)

    writer.add_outline_item(title="Contents and sources", page_number=0)
    for p in parts:
        index_of: dict[int, int] = {}
        outline = p["reader"].outline  # read before pages are modified by fitting
        for k, num in enumerate(p["keep"]):
            page = p["reader"].pages[num - 1]
            if a.fit:
                add_fitted(writer, page, a.fit)
            else:
                writer.add_page(page)
            index_of.setdefault(num - 1, p["start"] - 1 + k)
        top = writer.add_outline_item(title=p["label"], page_number=p["start"] - 1, bold=True)
        copy_outline(p["reader"], writer, outline, index_of, top)
    writer.add_metadata({
        "/Title": a.title,
        "/Creator": f"{a.generator} via Useful User Manuals",
        "/Subject": "Combined from " + "; ".join(p["src"].get("source_url") or p["label"] for p in parts),
    })
    with open(out, "wb") as f:
        writer.write(f)
    print(json.dumps({"ok": True, "out": str(out), "total_pages": len(writer.pages),
                      "parts": [{"label": p["label"], "start_page": p["start"], "pages": len(p["keep"])}
                                for p in parts]}, ensure_ascii=False))
    return 0


def cmd_render(a) -> int:
    typ = Path(a.typ).expanduser().resolve()
    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    typst_compile(typ, out, {"templates": str(TEMPLATES)})
    print(json.dumps({"ok": True, "out": str(out)}))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fetch", help="download (or copy) a manual into a workdir")
    f.add_argument("url", help="URL of the PDF, or a local path")
    f.add_argument("workdir")
    f.add_argument("--product", default="")
    f.add_argument("--source-url", default="", help="original URL when importing a local file")
    f.set_defaults(fn=cmd_fetch)

    m = sub.add_parser("map", help="per-page text, language and section hints")
    m.add_argument("workdir")
    m.add_argument("--ocr", choices=["auto", "always", "never"], default="auto")
    m.add_argument("--ocr-langs", default="eng", help="tesseract languages, e.g. eng+deu")
    m.set_defaults(fn=cmd_map)

    for name, fn in (("extract", cmd_extract), ("cover", cmd_cover)):
        e = sub.add_parser(name)
        e.add_argument("workdir")
        e.add_argument("--out", required=True)
        e.add_argument("--title", default="")
        e.add_argument("--generator", default="Claude")
        e.add_argument("--note", default="", help="one line shown on the cover, e.g. what was left out")
        if name == "extract":
            e.add_argument("--pages", required=True, help="e.g. 1-4,9,12-")
            e.add_argument("--no-cover", action="store_true")
        e.set_defaults(fn=fn)

    c = sub.add_parser("combine", help="join page selections from several workdirs into one PDF")
    c.add_argument("--part", nargs=3, action="append", required=True, metavar=("LABEL", "WORKDIR", "PAGES"),
                   help="repeat per document, in order; PAGES like 1-4,9 or 'all'")
    c.add_argument("--title", required=True)
    c.add_argument("--product", default="")
    c.add_argument("--out", required=True)
    c.add_argument("--fit", choices=sorted(PAPER), help="scale every page onto one paper size")
    c.add_argument("--generator", default="Claude")
    c.add_argument("--note", default="", help="one line shown on the cover, e.g. what was left out")
    c.set_defaults(fn=cmd_combine)

    r = sub.add_parser("render", help="compile a Typst guide that imports the plugin templates")
    r.add_argument("typ")
    r.add_argument("--out", required=True)
    r.set_defaults(fn=cmd_render)

    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
