#!/usr/bin/env python3
"""Put the pictures listed in assets/gallery.json into the pages.

  python scripts/build_images.py   (extract pictures from the PDFs)
  python scripts/apply_images.py   (this file)

Safe to run again: every picture slot it manages is marked with data-img.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GALLERY = json.loads((ROOT / "assets" / "gallery.json").read_text(encoding="utf-8"))
NAMES = {c["id"]: c["name"] for c in json.loads((ROOT / "assets" / "catalogue.json").read_text(encoding="utf-8"))}
SITE = GALLERY["site"]
COLLECTIONS = GALLERY["collections"]
SPACE_LABEL = {"living": "living room", "bathroom": "bathroom", "kitchen": "kitchen",
               "outdoor": "open-air space", "commercial": "commercial space"}


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def hero_art(text):
    """Point each page-top mosaic at the current cover of the collection it names."""
    def swap(match):
        src = COLLECTIONS[match.group(1)]["cover"]["src"] + "-1600.webp"
        return f'data-hero-img="{match.group(1)}" style="--hero-img: url(\'{src}\')"'
    return re.sub(r'data-hero-img="([^"]+)" style="[^"]*"', swap, text)


def write(name, text):
    (ROOT / name).write_bytes(hero_art(text).encode("utf-8"))


def img(rec, sizes, alt, slot=None, cls=None, eager=False):
    srcset = ", ".join(f"{rec['src']}-{s}.webp {s}w" for s in rec["sizes"])
    default = 1600 if 1600 in rec["sizes"] else rec["sizes"][-1]
    attrs = [f'src="{rec["src"]}-{default}.webp"', f'srcset="{srcset}"', f'sizes="{sizes}"',
             f'width="{rec["w"]}"', f'height="{rec["h"]}"', f'alt="{html.escape(alt)}"']
    if cls:
        attrs.insert(0, f'class="{cls}"')
    if slot:
        attrs.append(f'data-img="{slot}"')
    # Later hero slides load straight away but must not compete with the first one.
    priority = "low" if slot in ("hero-1", "hero-2") else "high"
    attrs.append(f'fetchpriority="{priority}"' if eager else 'loading="lazy"')
    return "<img " + " ".join(attrs) + ">"


def full(rec):
    return f"{rec['src']}-{rec['sizes'][-1]}.webp"


IMG_TAG = re.compile(r"<img\b[^>]*>")
MANAGED = re.compile(r'/assets/images/(?:catalogues|collections)/|data-img="')


def replace_slots(text, slots):
    """Replace managed <img> tags. slots maps slot name -> (record, alt)."""
    order = list(slots)
    seen = {"n": 0}

    def swap(match):
        tag = match.group(0)
        if not MANAGED.search(tag) or 'data-img="art-' in tag:
            return tag
        named = re.search(r'data-img="([^"]+)"', tag)
        if named:
            slot = named.group(1)
        else:
            slot = order[seen["n"]]
            seen["n"] += 1
        rec, alt = slots[slot]
        sizes = re.search(r'sizes="([^"]*)"', tag)
        eager = "fetchpriority=" in tag and slot.startswith("hero")
        kept = re.search(r'class="([^"]*)"', tag)
        cls = " ".join(c for c in (kept.group(1).split() if kept else []) if c != "catalogue-img") or None
        return img(rec, sizes.group(1) if sizes else "100vw", alt, slot=slot, cls=cls, eager=eager)

    out = IMG_TAG.sub(swap, text)
    return out


def room_alt(rec, extra=""):
    name = NAMES.get(rec["src"].split("/")[-2], "")
    return f"{name} tiles in a {extra or 'room'}, from the catalogue".strip()


# ---------- home

def home():
    text = read("index.html")
    slots = {}
    for i, rec in enumerate(SITE["hero"]):
        slots[f"hero-{i}"] = (rec, room_alt(rec))
    slots["intro"] = (SITE["intro"], room_alt(SITE["intro"], "living room"))
    for rec in SITE["spaces"]:
        slots[f"space-{rec['space']}"] = (rec, room_alt(rec, SPACE_LABEL[rec["space"]]))
    for slug in ("book-match", "glame", "paper-matt"):
        slots[f"feature-{slug}"] = (COLLECTIONS[slug]["cover"], f"{NAMES[slug]} tiles in a room")
    slots["statement"] = (SITE["statement"], "Tile slabs resting against a dark wall")
    for i, rec in enumerate(SITE["mosaic"]):
        slots[f"mosaic-{i}"] = (rec, room_alt(rec, SPACE_LABEL[rec["space"]]))
    slots["visit"] = (SITE["visit"], room_alt(SITE["visit"], "reception area"))
    for i, slug in enumerate(("carving-matt", "marble", "decor", "endless-1")):
        slots[f"reason-{i}"] = (COLLECTIONS[slug]["cover"], "")
    text = replace_slots(text, slots)
    hero = SITE["hero"][0]
    preload = ('<link rel="preload" as="image" href="{0}-1600.webp" imagesrcset="{1}" imagesizes="100vw" '
               'fetchpriority="high">').format(hero["src"], ", ".join(f"{hero['src']}-{s}.webp {s}w" for s in hero["sizes"]))
    text = re.sub(r'<link rel="preload" as="image"[^>]*>', preload, text)
    text = text.replace("Visual reference. Not a photograph of the showroom.",
                        "Room view from the catalogue. Not a photograph of the showroom.")
    write("index.html", text)


# ---------- collections list

def collections():
    text = read("collections.html")

    def card(match):
        block = match.group(0)
        slug = re.search(r'href="/collections/([^"]+)"', block).group(1)
        rec = COLLECTIONS[slug]["cover"]
        return IMG_TAG.sub(lambda m: img(rec, "(min-width: 1100px) 33vw, (min-width: 640px) 50vw, 100vw", f"{NAMES[slug]} tiles in a room" if COLLECTIONS[slug]["rooms"] else f"{NAMES[slug]} tile design",
                                         slot=f"cover-{slug}"), block, count=1)

    text = re.sub(r'<a class="catalogue-card__media[^>]*>.*?</a>', card, text, flags=re.S)
    write("collections.html", text)


# ---------- collection detail

def button(rec, caption, sizes):
    return ('              <button type="button" data-lightbox data-full="{0}" data-caption="{1}">\n'
            '                {2}\n'
            '              </button>').format(full(rec), html.escape(caption), img(rec, sizes, caption))


def detail_gallery(slug):
    data = COLLECTIONS[slug]
    name = NAMES[slug]
    parts = ['          <div class="detail-media" data-lightbox-group>']
    if data["rooms"]:
        parts.append('            <h3 class="detail-media__title">In a room</h3>')
        parts.append('            <div class="detail-media__grid detail-media__grid--rooms">')
        for i, rec in enumerate(data["rooms"], start=1):
            sizes = "(min-width: 1024px) 60vw, 100vw" if i == 1 else "(min-width: 1024px) 30vw, 50vw"
            parts.append(button(rec, f"{name} — room view {i}", sizes))
        parts.append("            </div>")
    if data["designs"]:
        parts.append('            <h3 class="detail-media__title">Tile designs</h3>')
        parts.append('            <div class="detail-media__grid detail-media__grid--designs">')
        for i, rec in enumerate(data["designs"], start=1):
            parts.append(button(rec, f"{name} — design {i}", "(min-width: 1024px) 30vw, 50vw"))
        parts.append("            </div>")
        parts.append('            <p class="caption">A selection from the catalogue. Open the PDF for every design and its shade code.</p>')
    parts.append("          </div>\n")
    return "\n".join(parts)


def collection():
    text = read("collection.html")
    pattern = re.compile(
        r'(<article class="collection-panel" id="([^"]+)"[^>]*>\s*<div class="detail-grid">\n)'
        r'\s*<div class="detail-(?:gallery|media)\b.*?\n(?=\s*<div class="detail-copy">)', re.S)
    text, n = pattern.subn(lambda m: m.group(1) + detail_gallery(m.group(2)), text)
    assert n == len(COLLECTIONS), f"expected {len(COLLECTIONS)} panels, changed {n}"
    write("collection.html", text)


# ---------- inspiration

def inspiration():
    text = read("inspiration.html")
    figures = []
    for rec in SITE["inspiration"]:
        slug = rec["src"].split("/")[-2]
        caption = f"{NAMES[slug]} — {rec.get('label') or SPACE_LABEL[rec['space']]}"
        figures.append(
            '          <figure class="shot" data-space="{0}">\n'
            '            <button type="button" data-lightbox data-full="{1}">{2}</button>\n'
            '            <figcaption>{3}</figcaption>\n'
            '          </figure>'.format(rec["space"], full(rec),
                                         img(rec, "(min-width: 1300px) 25vw, (min-width: 900px) 33vw, 50vw", caption),
                                         html.escape(caption)))
    block = '<div class="gallery">\n' + "\n".join(figures) + "\n        </div>"
    text, n = re.subn(r'<div class="gallery">.*?\n        </div>(?=\n      </div>\n    </section>)', lambda m: block, text, flags=re.S)
    assert n == 1, "inspiration gallery not found"
    text = re.sub(r'(<p data-gallery-count[^>]*>)\d+ images', rf"\g<1>{len(figures)} images", text)
    text = text.replace("Catalogue covers from the showroom PDFs. They are not photographs of completed projects.",
                        "Room views from the showroom catalogues. They are not photographs of completed projects.")
    write("inspiration.html", text)


# ---------- about

def about():
    text = read("about.html")
    serve = next(r for r in SITE["spaces"] if r["space"] == "commercial")
    slots = {"about-band": (SITE["spaces"][0], room_alt(SITE["spaces"][0], "living room")),
             "serve": (serve, ""),
             "about": (SITE["about"], room_alt(SITE["about"], "living room"))}
    text = re.sub(r'<img src="/assets/images/about-interior[^>]*>',
                  lambda m: img(SITE["about"], "(min-width: 1024px) 52vw, 100vw", slots["about"][1], slot="about"), text)
    text = replace_slots(text, slots)
    write("about.html", text)


def contact():
    write("contact.html", read("contact.html"))


if __name__ == "__main__":
    home()
    contact()
    collections()
    collection()
    inspiration()
    about()
    print("pages updated")
