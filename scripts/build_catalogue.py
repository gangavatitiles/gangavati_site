#!/usr/bin/env python3
"""Generate catalogue covers from assets/tiles_collections/*.pdf."""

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


def finishes_for(slug: str, name: str) -> list[str]:
    key = (slug + " " + name).lower()
    if "matt" in key and "glame" not in key:
        return ["matte"]
    if "carving" in key:
        return ["matte"]
    return ["polished"]


def colours_for(slug: str) -> list[str]:
    if slug in ("light-dark", "marble", "book-match"):
        return ["white", "grey"]
    if slug in ("rico", "decor", "3d"):
        return ["grey", "beige"]
    return ["grey", "beige", "white"]


def spaces_default() -> list[str]:
    return ["living", "bathroom", "kitchen", "commercial"]


def render_cover(pdf: Path, slug: str) -> tuple[int, int]:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    tmp = Path("/tmp") / f"gt-{slug}-cover"
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-f",
            "1",
            "-l",
            "1",
            "-r",
            "140",
            str(pdf),
            str(tmp),
        ],
        check=True,
        capture_output=True,
    )
    png = next(Path("/tmp").glob(f"gt-{slug}-cover-*.png"))
    img = Image.open(png).convert("RGB")
    w, h = img.size
    for max_w, suffix in ((1800, "1800"), (960, "960")):
        out = img.resize((max_w, round(h * max_w / w)), Image.Resampling.LANCZOS) if w > max_w else img
        out.save(IMG_DIR / f"{slug}-cover-{suffix}.webp", "WEBP", quality=82, method=6)
    png.unlink(missing_ok=True)
    return w, h


def main():
    items = []
    for pdf in sorted(PDF_DIR.glob("*.pdf")):
        slug = slugify(pdf.name)
        meta = pdf_meta(pdf)
        name = display_name(pdf.name, meta["title"])
        w, h = render_cover(pdf, slug)
        from urllib.parse import quote

        rel_pdf = "/assets/tiles_collections/" + quote(pdf.name)
        items.append(
            {
                "id": slug,
                "name": name,
                "pdf": rel_pdf,
                "file": pdf.name,
                "size": meta["size"],
                "spaces": spaces_default(),
                "finishes": finishes_for(slug, name),
                "colours": colours_for(slug),
                "cover_w": w,
                "cover_h": h,
            }
        )
        print("cover", slug, w, h)

    data_path = ROOT / "assets" / "catalogue.json"
    data_path.write_text(json.dumps(items, indent=2) + "\n")
    print("wrote", data_path, len(items), "collections")


if __name__ == "__main__":
    main()