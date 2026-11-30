#!/usr/bin/env python3
"""Generate catalogue imagery from assets/tiles_collections/*.pdf (product pages, not covers)."""

import json
import re
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "assets" / "tiles_collections"
IMG_DIR = ROOT / "assets" / "images" / "catalogues"


def slugify(filename: str) -> str:
    stem = Path(filename).stem.strip()
    special = {
        "BookMatch": "book-match",
        "PaperMatt": "paper-matt",
        "CarvingMatt": "carving-matt",
        "LightDark": "light-dark",
        "3D": "3d",
    }
    if stem in special:
        return special[stem]
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


def display_name(filename: str, title: str) -> str:
    stem = Path(filename).stem.strip()
    names = {
        "BookMatch": "Book Match",
        "PaperMatt": "Paper Matt",
        "CarvingMatt": "Carving Matt",
        "LightDark": "Light / Dark",
        "DC 4x2": "DC 4×2",
        "Decor": "Decor",
        "Endless 1": "Endless Vol. 1",
        "Endless 2": "Endless Vol. 2",
        "3D": "3D",
        "Glame": "Glame",
        "Marble": "Marble",
        "Matt": "Matt",
        "Rico": "Rico",
    }
    if stem in names:
        return names[stem]
    clean = re.sub(r"\s*\.cdr$", "", title, flags=re.I).strip()
    if clean and "600" not in clean[:20]:
        return clean.title()
    return stem


def pdf_page_count(path: Path) -> int:
    out = subprocess.check_output(["pdfinfo", str(path)], text=True, errors="replace")
    for line in out.splitlines():
        if line.lower().startswith("pages:"):
            return int(line.split(":")[1].strip())
    return 1


def pdf_meta(path: Path) -> dict:
    out = subprocess.check_output(["pdfinfo", str(path)], text=True, errors="replace")
    title = ""
    for line in out.splitlines():
        if line.lower().startswith("title:"):
            title = line.split(":", 1)[1].strip()
    size = "600×1200 mm"
    if "2x4" in title.lower() or "2×4" in title.lower():
        size = "Double charge 2×4"
    return {"title": title, "size": size}


def page_text(pdf: Path, page: int) -> str:
    try:
        return subprocess.check_output(
            ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
            text=True,
            errors="replace",
        ).strip()
    except subprocess.CalledProcessError:
        return ""


def find_index_page(pdf: Path, pages: int) -> int | None:
    for p in range(1, min(pages, 18) + 1):
        text = page_text(pdf, p)
        if not text:
            continue
        head = text.split("\n", 1)[0].strip().upper()
        if head == "INDEX" or head.startswith("INDEX "):
            return p
    return None


def product_pages(pdf: Path, pages: int) -> list[int]:
    index = find_index_page(pdf, pages)
    start = (index + 1) if index else (5 if pages >= 5 else 2 if pages >= 2 else 1)
    start = min(start, pages)
    picks = [start]
    for p in range(start + 1, min(start + 3, pages + 1)):
        picks.append(p)
    return picks


def crop_product_frame(img: Image.Image) -> Image.Image:
    """Remove typical SUNCORE header/footer and side margins."""
    w, h = img.size
    if w >= h * 1.05:
        box = (int(w * 0.05), int(h * 0.19), int(w * 0.95), int(h * 0.81))
    else:
        # Portrait layouts (e.g. DC 4×2): lower band is the in-room tile preview.
        box = (int(w * 0.02), int(h * 0.54), int(w * 0.92), int(h * 0.90))
    return img.crop(box)


def render_pdf_page(pdf: Path, page: int, slug: str, tag: str) -> Image.Image:
    prefix = Path("/tmp") / f"gt-{slug}-{tag}"
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-f",
            str(page),
            "-l",
            str(page),
            "-r",
            "150",
            str(pdf),
            str(prefix),
        ],
        check=True,
        capture_output=True,
    )
    png = next(Path("/tmp").glob(f"gt-{slug}-{tag}-*.png"))
    img = Image.open(png).convert("RGB")
    png.unlink(missing_ok=True)
    return img


def save_webp_variants(img: Image.Image, stem: str) -> tuple[int, int]:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    w, h = img.size
    for max_w, suffix in ((1800, "1800"), (960, "960")):
        if w > max_w:
            out = img.resize((max_w, round(h * max_w / w)), Image.Resampling.LANCZOS)
        else:
            out = img
        out.save(IMG_DIR / f"{stem}-{suffix}.webp", "WEBP", quality=84, method=6)
    return w, h


def parse_page_specs(text: str) -> dict:
    finish = ""
    sample = ""
    m = re.search(r"FINISH[:-]\s*(.+)", text, re.I)
    if m:
        finish = m.group(1).strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in lines[:8]:
        up = ln.upper()
        if up.startswith("FINISH") or up.startswith("SIZE") or up.startswith("SCAN"):
            continue
        if len(ln) >= 4 and not ln.lower().startswith("back to"):
            sample = ln
            break
    blurb = ""
    if sample:
        blurb = f"Featured shade: {sample}."
    if finish:
        blurb = (blurb + " " if blurb else "") + f"Finish: {finish}."
    return {"sample": sample, "finish": finish, "blurb": blurb.strip()}


# What each catalogue holds: where it goes, how it looks, and its finish.
TAGS = {
    "3d": [
        [
            "wall",
            "feature"
        ],
        [
            "patterned"
        ],
        "glossy"
    ],
    "book-match": [
        [
            "floor",
            "wall",
            "feature"
        ],
        [
            "marble",
            "patterned"
        ],
        "glossy"
    ],
    "carving-matt": [
        [
            "floor",
            "wall"
        ],
        [
            "marble",
            "plain"
        ],
        "matt"
    ],
    "dc-4x2": [
        [
            "floor"
        ],
        [
            "plain"
        ],
        "glossy"
    ],
    "decor": [
        [
            "wall",
            "feature"
        ],
        [
            "patterned"
        ],
        "glossy"
    ],
    "endless-1": [
        [
            "floor",
            "wall"
        ],
        [
            "marble",
            "plain"
        ],
        "glossy"
    ],
    "endless-2": [
        [
            "floor",
            "wall"
        ],
        [
            "marble"
        ],
        "glossy"
    ],
    "glame": [
        [
            "floor",
            "wall",
            "feature"
        ],
        [
            "marble",
            "patterned"
        ],
        "glossy"
    ],
    "light-dark": [
        [
            "floor",
            "wall"
        ],
        [
            "marble"
        ],
        "glossy"
    ],
    "marble": [
        [
            "floor",
            "wall"
        ],
        [
            "marble"
        ],
        "glossy"
    ],
    "matt": [
        [
            "floor",
            "wall"
        ],
        [
            "plain",
            "wood"
        ],
        "matt"
    ],
    "paper-matt": [
        [
            "floor",
            "wall"
        ],
        [
            "marble",
            "plain"
        ],
        "matt"
    ],
    "rico": [
        [
            "floor",
            "wall",
            "feature"
        ],
        [
            "marble",
            "patterned"
        ],
        "glossy"
    ]
}
DEFAULT_TAGS = [["floor", "wall"], ["plain"], "glossy"]


def main():
    items = []
    for pdf in sorted(PDF_DIR.glob("*.pdf")):
        slug = slugify(pdf.name)
        meta = pdf_meta(pdf)
        name = display_name(pdf.name, meta["title"])
        pages = pdf_page_count(pdf)
        preview_pages = product_pages(pdf, pages)
        specs = parse_page_specs(page_text(pdf, preview_pages[0]))

        cover_w, cover_h = 0, 0
        for i, page in enumerate(preview_pages, start=1):
            raw = render_pdf_page(pdf, page, slug, f"p{page}")
            cropped = crop_product_frame(raw)
            stem = f"{slug}-cover" if i == 1 else f"{slug}-shot-{i:02d}"
            w, h = save_webp_variants(cropped, stem)
            if i == 1:
                cover_w, cover_h = w, h

        from urllib.parse import quote

        rel_pdf = "/assets/tiles_collections/" + quote(pdf.name)
        items.append(
            {
                "id": slug,
                "name": name,
                "pdf": rel_pdf,
                "file": pdf.name,
                "size": meta["size"],
                "uses": TAGS.get(slug, DEFAULT_TAGS)[0],
                "looks": TAGS.get(slug, DEFAULT_TAGS)[1],
                "finish": TAGS.get(slug, DEFAULT_TAGS)[2],
                "cover_w": cover_w,
                "cover_h": cover_h,
                "preview_pages": preview_pages,
                "sample_product": specs["sample"],
                "finish_label": specs["finish"],
                "description": specs["blurb"]
                or "Tile patterns and shade codes are in the PDF. Confirm availability at the showroom.",
            }
        )
        print("preview", slug, preview_pages, cover_w, "x", cover_h, specs["sample"] or "-")

    data_path = ROOT / "assets" / "catalogue.json"
    data_path.write_text(json.dumps(items, indent=2) + "\n")
    print("wrote", data_path, len(items), "collections")


if __name__ == "__main__":
    main()