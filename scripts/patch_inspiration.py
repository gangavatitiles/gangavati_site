#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "assets" / "catalogue.json").read_text())

sizes = "(min-width: 1000px) 33vw, (min-width: 700px) 50vw, 100vw"

# Twelve inspiration slots — catalogue product pages (not PDF cover/branding art).
slots = [
    ("bathroom", "carving-matt"),
    ("bathroom", "paper-matt"),
    ("bathroom", "matt"),
    ("living", "book-match"),
    ("living", "endless-1"),
    ("living", "light-dark"),
    ("kitchen", "decor"),
    ("kitchen", "glame"),
    ("outdoor", "3d"),
    ("outdoor", "rico"),
    ("commercial", "dc-4x2"),
    ("commercial", "endless-2"),
]


def shot(space, slug):
    c = next(x for x in DATA if x["id"] == slug)
    w = c.get("cover_w", 1800)
    h = c.get("cover_h", 1273)
    label = c["name"]
    cap = f"{label} — catalogue preview"
    return f"""          <figure class="shot" data-space="{space}">
            <button type="button" data-lightbox><img class="catalogue-img" src="/assets/images/catalogues/{slug}-cover-1800.webp" srcset="/assets/images/catalogues/{slug}-cover-960.webp 960w, /assets/images/catalogues/{slug}-cover-1800.webp 1800w" sizes="{sizes}" width="{w}" height="{h}" alt="{cap}" loading="lazy"></button>
            <figcaption>{cap}</figcaption>
          </figure>"""


gallery = "\n".join(shot(s, slug) for s, slug in slots)
path = ROOT / "inspiration.html"
text = path.read_text()
start = text.find('        <div class="gallery">')
end = text.find('        <div class="empty-state" data-gallery-empty')
path.write_text(text[: start + len('        <div class="gallery">\n')] + gallery + "\n" + text[end:])

about = ROOT / "about.html"
about.write_text(
    about.read_text().replace(
        'style="width:100%; max-height:70vh; object-fit:cover;"',
        'class="catalogue-img" style="width:100%; max-height:70vh; object-fit:contain; background:var(--surface);"',
    )
)

idx = ROOT / "index.html"
idx.write_text(
    idx.read_text().replace(
        "Styled references for planning a visit. These are not photographs of completed Gangavati projects.",
        "Catalogue previews from showroom PDFs — tile patterns, not branding pages or unrelated stock photos.",
    )
)
print("patched inspiration, about, index copy")