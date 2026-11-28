#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "assets/catalogue.json").read_text())

# 12 gallery shots mapped to catalogue covers
slots = [
    ("bathroom", "carving-matt", "Carving Matt catalogue"),
    ("bathroom", "book-match", "Book Match catalogue"),
    ("bathroom", "paper-matt", "Paper Matt catalogue"),
    ("living", "book-match", "Book Match catalogue"),
    ("living", "endless-1", "Endless Vol. 1 catalogue"),
    ("kitchen", "decor", "Decor catalogue"),
    ("kitchen", "glame", "Glame catalogue"),
    ("outdoor", "3d", "3D catalogue"),
    ("outdoor", "rico", "Rico catalogue"),
    ("commercial", "light-dark", "Light / Dark catalogue"),
    ("living", "carving-matt", "Carving Matt catalogue"),
    ("bathroom", "matt", "Matt catalogue"),
]

sizes = "(min-width: 1000px) 33vw, (min-width: 700px) 50vw, 100vw"

def shot(space, slug, label):
    cap = label + " — catalogue reference"
    return f"""          <figure class="shot" data-space="{space}">
            <button type="button" data-lightbox><img src="/assets/images/catalogues/{slug}-cover-1800.webp" srcset="/assets/images/catalogues/{slug}-cover-960.webp 960w, /assets/images/catalogues/{slug}-cover-1800.webp 1800w" sizes="{sizes}" width="1800" height="1273" alt="{cap}" loading="lazy"></button>
            <figcaption>{cap}</figcaption>
          </figure>"""

gallery = "\n".join(shot(s, slug, label) for s, slug, label in slots)
path = ROOT / "inspiration.html"
text = path.read_text()
start = text.find('        <div class="gallery">')
end = text.find('        <div class="empty-state" data-gallery-empty')
path.write_text(text[: start + len('        <div class="gallery">\n')] + gallery + "\n" + text[end:])
path.write_text(
    path.read_text().replace(
        "A gallery of styled references for planning. These photographs are not Gangavati project records.",
        "Catalogue covers from the showroom PDFs. They are not photographs of completed projects.",
    )
)
about = ROOT / "about.html"
about.write_text(
    about.read_text().replace(
        '/assets/images/marble-floor-1800.webp" srcset="/assets/images/marble-floor-960.webp 960w, /assets/images/marble-floor-1800.webp 1800w',
        '/assets/images/catalogues/light-dark-cover-1800.webp" srcset="/assets/images/catalogues/light-dark-cover-960.webp 960w, /assets/images/catalogues/light-dark-cover-1800.webp 1800w',
    ).replace(
        'alt="Pale marble-look tiles inside a shower"',
        'alt="Light / Dark catalogue cover"',
    ).replace(
        "These photographs are licensed references for atmosphere and material, not a record of Gangavati installations.",
        "Catalogue imagery comes from the showroom PDFs, not from completed Gangavati installations.",
    )
)
idx = ROOT / "index.html"
idx.write_text(
    idx.read_text().replace(
        "Styled references for planning a visit. These are not photographs of completed Gangavati projects.",
        "Catalogue covers from the showroom PDFs — not photographs of completed projects.",
    ).replace(
        "Marble looks, stone, wood effects, and patterned surfaces each change a room in a different way.",
        "Book Match, Glame, Paper Matt, and the other catalogues each suit different rooms and light.",
    )
)
print("patched inspiration, about, index copy")