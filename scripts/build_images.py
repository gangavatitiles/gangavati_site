#!/usr/bin/env python3
"""Pull clean, high-resolution images out of the catalogue PDFs.

  python scripts/build_images.py

Needs only pypdf, Pillow and numpy (no poppler). For every PDF in
assets/tiles_collections it finds:

  rooms    interior scenes that show the tiles in use
  designs  single tile designs, cropped to the tile faces only, so the
           shade code above and the finish/size text below are left out

Index pages (grids of small swatches with names) are never used.

Output goes to assets/images/collections/<collection>/ as 1600px and 800px
WebP (plus 2400px for the hero pictures) and is listed in assets/gallery.json.
Hand-picked pictures for the hero, space cards and covers are in
scripts/image_picks.json. Run scripts/apply_images.py afterwards.
"""

import io
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "assets" / "tiles_collections"
OUT_DIR = ROOT / "assets" / "images" / "collections"
PICKS = json.loads((ROOT / "scripts" / "image_picks.json").read_text(encoding="utf-8"))

SLUGS = {
    "BookMatch": "book-match", "PaperMatt": "paper-matt", "CarvingMatt": "carving-matt",
    "LightDark": "light-dark", "3D": "3d", "DC 4x2": "dc-4x2", "Decor": "decor",
    "Endless 1": "endless-1", "Endless 2": "endless-2", "Glame": "glame", "Marble": "marble", "Matt": "matt", "Rico": "rico",
}
MAX_ROOMS = 6
MAX_DESIGNS = 12
SIZES = (1600, 800)
HERO_SIZE = 2400


# ---------- reading the PDFs

def xobjects(page):
    res = page.get("/Resources")
    if res is None:
        return
    xo = res.get_object().get("/XObject")
    if xo is None:
        return
    xo = xo.get_object()
    for key in xo:
        obj = xo[key].get_object()
        if obj.get("/Subtype") == "/Image":
            yield key, obj
        elif obj.get("/Subtype") == "/Form":
            inner = obj.get("/Resources")
            if inner is not None and inner.get_object().get("/XObject") is not None:
                inner = inner.get_object()["/XObject"].get_object()
                for key2 in inner:
                    obj2 = inner[key2].get_object()
                    if obj2.get("/Subtype") == "/Image":
                        yield key + key2, obj2


def is_jpeg(obj):
    f = obj.get("/Filter")
    return f == "/DCTDecode" or (isinstance(f, list) and list(f) == ["/DCTDecode"])


def decode(obj, draft=None):
    img = Image.open(io.BytesIO(obj._data))
    if draft:
        img.draft("RGB", (draft, draft))
    return img.convert("RGB")


# ---------- telling pictures apart

def white_edges(a):
    h, w = a.shape
    t = max(2, int(h * 0.02))
    s = max(2, int(w * 0.02))
    return all((st > 238).mean() > 0.97 for st in (a[:t], a[-t:], a[:, :s], a[:, -s:]))


def tile_band(a):
    """Largest block of content on a white sheet, as fractions (x0, y0, x1, y1)."""
    h, w = a.shape
    content = a < 236
    rows = content.sum(axis=1) >= 3
    best = None
    start = None
    gap = 0
    maxgap = max(1, int(h * 0.004))
    for y in range(h + 1):
        on = y < h and rows[y]
        if on:
            if start is None:
                start = y
            gap = 0
        elif start is not None:
            gap += 1
            if gap > maxgap or y == h:
                end = y - gap + 1
                if best is None or end - start > best[1] - best[0]:
                    best = (start, end)
                start = None
                gap = 0
    if best is None:
        return None
    y0, y1 = best
    if (y1 - y0) < 0.33 * h:
        return None
    cols = content[y0:y1].sum(axis=0) >= max(3, int((y1 - y0) * 0.05))
    xs = np.where(cols)[0]
    if len(xs) == 0 or (xs[-1] + 1 - xs[0]) < 0.5 * w:
        return None
    return [xs[0] / w, y0 / h, (xs[-1] + 1) / w, y1 / h]


def features(img):
    g = np.asarray(img.convert("L").resize((16, 16), Image.LANCZOS), dtype=float)
    h8 = np.asarray(img.convert("L").resize((9, 8), Image.LANCZOS), dtype=float)
    return float(g.std()), (h8[:, 1:] > h8[:, :-1]).flatten()


def scan(pdf, slug):
    """Return every usable picture in one PDF as dicts with kind room / design / texture."""
    found = []
    reader = PdfReader(str(pdf))
    for index, page in enumerate(reader.pages):
        objs = list(xobjects(page))
        n_imgs = sum(1 for _, o in objs if int(o["/Width"]) >= 150)
        for key, obj in objs:
            w, h = int(obj["/Width"]), int(obj["/Height"])
            if not is_jpeg(obj) or max(w, h) < 1500:
                continue
            try:
                small = decode(obj, draft=1100)
            except Exception:
                continue
            a = np.asarray(small.convert("L"))
            item = {"slug": slug, "page": index + 1, "key": key, "w": w, "h": h, "obj": obj, "box": None}
            if white_edges(a):
                box = tile_band(a)
                if box is None or n_imgs > 6:
                    continue  # index pages and text pages
                item["box"] = box
                x0, y0, x1, y1 = box
                view = small.crop((int(x0 * small.width), int(y0 * small.height),
                                   int(x1 * small.width), int(y1 * small.height)))
                std, dh = features(view)
                ratio = view.width / view.height
                kind = "design" if ratio >= 1.7 else ("room" if std > 18 else None)
            else:
                std, dh = features(small)
                ratio = w / h
                if 1.2 <= ratio <= 1.95 and std > 18 and w >= 1800:
                    kind = "room"
                elif std <= 18 and w * h >= 1_000_000 and 1.5 <= ratio <= 3.3:
                    kind = "texture"
                else:
                    kind = None
            if kind is None:
                continue
            item.update(kind=kind, hash=dh, photo=item["box"] is None)
            found.append(item)
    return found


def spread(items, count):
    if len(items) <= count:
        return list(items)
    step = len(items) / count
    return [items[int(i * step)] for i in range(count)]


def dedupe(items):
    kept = []
    for it in items:
        if any((it["hash"] != k["hash"]).sum() <= 6 for k in kept):
            continue
        kept.append(it)
    return kept


# ---------- writing files

def export(item, stem, sizes):
    img = decode(item["obj"])
    if item["box"]:
        x0, y0, x1, y1 = item["box"]
        inset = 6
        img = img.crop((int(x0 * img.width) + inset, int(y0 * img.height) + inset,
                        int(x1 * img.width) - inset, int(y1 * img.height) - inset))
    out_dir = OUT_DIR / item["slug"]
    out_dir.mkdir(parents=True, exist_ok=True)
    w, h = img.size
    for size in sizes:
        if w > size:
            out = img.resize((size, round(h * size / w)), Image.LANCZOS)
        else:
            out = img
        out.save(out_dir / f"{stem}-{size}.webp", "WEBP", quality=82, method=6)
    big = min(w, max(sizes))
    return {"src": f"/assets/images/collections/{item['slug']}/{stem}", "w": big, "h": round(h * big / w),
            "page": item["page"], "sizes": sorted(s for s in sizes)}


def find_room(rooms, page):
    on_page = [r for r in rooms if r["page"] == page]
    if not on_page:
        raise SystemExit(f"image_picks.json: no room picture on page {page} of {rooms[0]['slug'] if rooms else '?'}")
    return max(on_page, key=lambda r: (r["photo"], r["w"] * r["h"]))


def main():
    # Collections whose PDFs are not in SLUGS (those in tiles_collections/2026) have
    # pictures that were prepared separately: keep their folders and gallery entries.
    gallery_file = ROOT / "assets" / "gallery.json"
    old = json.loads(gallery_file.read_text(encoding="utf-8"))["collections"] if gallery_file.exists() else {}
    kept = {slug: data for slug, data in old.items() if slug not in SLUGS.values()}
    for slug in SLUGS.values():
        if (OUT_DIR / slug).exists():
            shutil.rmtree(OUT_DIR / slug)
    hero_keys = {(p["slug"], p["page"]) for p in PICKS["site"].values() for p in (p if isinstance(p, list) else [p])
                 if p.get("hero")}
    wanted = {}  # (slug, page) -> True for every hand-picked picture
    for value in PICKS["site"].values():
        for p in (value if isinstance(value, list) else [value]):
            wanted[(p["slug"], p["page"])] = True

    gallery = {"collections": {}, "site": {}}
    exported = {}  # (slug, page) -> record
    for pdf in sorted(PDF_DIR.glob("*.pdf")):
        slug = SLUGS[pdf.stem.strip()]
        items = scan(pdf, slug)
        all_rooms = [i for i in items if i["kind"] == "room"]
        rooms = dedupe([r for r in all_rooms if r["page"] > 3])
        designs = [i for i in items if i["kind"] == "design"]
        if len(designs) < 4:
            designs = dedupe([i for i in items if i["kind"] == "texture"])

        cover_page = PICKS["covers"].get(slug)
        chosen = []
        if cover_page:
            chosen.append(find_room(all_rooms, cover_page))
        for page in sorted(p for (s, p) in wanted if s == slug):
            room = find_room(all_rooms, page)
            if room not in chosen and page > 3:
                chosen.append(room)
        for room in spread(rooms, MAX_ROOMS):
            if len(chosen) >= MAX_ROOMS:
                break
            if room not in chosen:
                chosen.append(room)
        chosen = chosen[:max(MAX_ROOMS, 1 + sum(1 for (s, p) in wanted if s == slug))]

        room_records = []
        for n, room in enumerate(chosen, start=1):
            sizes = SIZES + ((HERO_SIZE,) if (slug, room["page"]) in hero_keys else ())
            rec = export(room, f"room-{n:02d}", sizes)
            room_records.append(rec)
            exported.setdefault((slug, room["page"]), rec)
        # hand-picked pictures from cover pages (not part of the collection gallery)
        for (s, page) in wanted:
            if s == slug and (slug, page) not in exported:
                room = find_room(all_rooms, page)
                sizes = SIZES + ((HERO_SIZE,) if (slug, page) in hero_keys else ())
                exported[(slug, page)] = export(room, f"feature-p{page}", sizes)

        design_records = [export(d, f"design-{n:02d}", SIZES)
                          for n, d in enumerate(spread(designs, MAX_DESIGNS), start=1)]
        gallery["collections"][slug] = {"cover": room_records[0] if room_records else None,
                                        "rooms": room_records, "designs": design_records}
        print(f"{slug}: {len(room_records)} rooms, {len(design_records)} designs", flush=True)

    for name, value in PICKS["site"].items():
        def rec(p):
            r = dict(exported[(p["slug"], p["page"])])
            r.update({k: v for k, v in p.items() if k not in ("page",)})
            return r
        gallery["site"][name] = [rec(p) for p in value] if isinstance(value, list) else rec(value)

    gallery["collections"].update(kept)
    (ROOT / "assets" / "gallery.json").write_text(json.dumps(gallery, indent=1) + "\n", encoding="utf-8")
    total = sum(f.stat().st_size for f in OUT_DIR.rglob("*.webp"))
    print(f"wrote assets/gallery.json; {sum(1 for _ in OUT_DIR.rglob('*.webp'))} files, {total / 1e6:.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
