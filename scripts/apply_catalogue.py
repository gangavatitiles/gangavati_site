#!/usr/bin/env python3
"""Apply assets/catalogue.json to HTML, CSS, and config.js."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "assets/catalogue.json").read_text())
COUNT = len(DATA)


IMG_DIR = ROOT / "assets" / "images" / "catalogues"


def cover_src(slug: str, width: int = 1800, stem: str = "cover") -> str:
    return f"/assets/images/catalogues/{slug}-{stem}-{width}.webp"


def entry_for(slug_or_item) -> dict:
    if isinstance(slug_or_item, dict):
        return slug_or_item
    return next(c for c in DATA if c["id"] == slug_or_item)


def img(
    slug_or_item,
    alt: str,
    sizes: str,
    lazy: bool = False,
    img_class: str = "catalogue-img",
    stem: str = "cover",
) -> str:
    c = entry_for(slug_or_item)
    slug = c["id"]
    lazy_attr = ' loading="lazy"' if lazy else (' fetchpriority="high"' if "100vw" in sizes else "")
    cls = f' class="{img_class}"' if img_class else ""
    w = int(c.get("cover_w") or 1800)
    h = int(c.get("cover_h") or max(900, round(w * 0.7)))
    return (
        f'<img src="{cover_src(slug, 1800, stem)}" srcset="{cover_src(slug, 960, stem)} 960w, {cover_src(slug, 1800, stem)} 1800w" '
        f'sizes="{sizes}" width="{w}" height="{h}" alt="{alt}"{cls}{lazy_attr}>'
    )


def gallery_buttons(c: dict) -> str:
    stems = [("cover", f'{c["name"]} — catalogue preview')]
    for i in (2, 3):
        if (IMG_DIR / f'{c["id"]}-shot-{i:02d}-1800.webp').exists():
            stems.append((f"shot-{i:02d}", f'{c["name"]} — shade reference {i - 1}'))
    parts = []
    for stem, caption in stems:
        parts.append(
            f"""            <button type="button" data-lightbox data-caption="{caption}">
              {img(c, caption, "(min-width: 900px) 62vw, 100vw", stem=stem)}
            </button>"""
        )
    return "\n".join(parts)


def wa_text(name: str) -> str:
    from urllib.parse import quote

    return (
        "https://wa.me/919167343708?text="
        + quote(f"Hello Gangavati Tiles, I would like to enquire about the {name} collection.")
    )


def build_config_js() -> str:
  catalog = []
  for c in DATA:
      catalog.append(
          "    {\n"
          f'      id: "{c["id"]}",\n'
          f'      name: "{c["name"]}",\n'
          f'      pdf: "{c["pdf"]}",\n'
          f'      size: "{c["size"]}",\n'
          f'      uses: {json.dumps(c["uses"])},\n'
          f'      looks: {json.dumps(c["looks"])},\n'
          f'      finish: "{c["finish"]}"\n'
          "    }"
      )
  return f"""/* Shared business settings and showroom catalogue */
window.GT = {{
  name: "Gangavati Tiles",
  productionUrl: "https://www.gangavatitiles.com",
  phoneDisplay: "+91 91673 43708",
  phoneTel: "+919167343708",
  whatsapp: "919167343708",
  email: "aditya@gangavatitiles.co.in",
  hours: "",
  hoursLabel: "Opening hours to be confirmed",
  addressLines: [
    "Shop No.6, New Poonam Regency CHS",
    "MTNL Rd, nr. DCB BANK, Sai Baba Nagar",
    "Mira Road East, Mira Bhayandar, Maharashtra 401107"
  ],
  mapsQuery:
    "Shop No.6, New Poonam Regency CHS, MTNL Rd, nr. DCB BANK, Sai Baba Nagar, Mira Road East, Mira Bhayandar, Maharashtra 401107",
  social: {{ instagram: "https://www.instagram.com/gangavati_tilesmumbai", facebook: "https://www.facebook.com/share/1HMBx5BT1r/" }},
  /* Form-to-email service: enquiries are delivered to the showroom inbox. */
  formEndpoint: "https://formsubmit.co/ajax/aditya@gangavatitiles.co.in",
  catalogue: [
{",\n".join(catalog)}
  ]
}};
"""


def build_known_js() -> str:
    lines = [f'        "{c["id"]}": "{c["name"]}"' for c in DATA]
    return "      var known = {\n" + ",\n".join(lines) + "\n      };"
  

def build_names_js() -> str:
    lines = []
    for c in DATA:
        lead = f'{c["name"]} catalogue ({c["size"]}). Open the PDF for shades; confirm stock at the showroom.'
        lines.append(f'              "{c["id"]}": ["{c["name"]}", "{lead}"],')
    return "            var names = {\n" + "\n".join(lines) + "\n            };"
  

def build_catalogue_cards() -> str:
    parts = []
    for i, c in enumerate(DATA):
        flip = ' is-flip' if i % 2 else ""
        uses = " ".join(c["uses"])
        looks = " ".join(c["looks"])
        alt = f'{c["name"]} catalogue cover'
        parts.append(
            f"""          <article class="catalogue-card{flip}" data-collection-card data-name="{c["name"].lower()}" data-use="{uses}" data-look="{looks}" data-finish="{c["finish"]}">
            <a class="catalogue-card__media media-zoom" href="/collections/{c["id"]}">
              {img(c["id"], alt, "(min-width: 800px) 58vw, 100vw", lazy=True)}
            </a>
            <div>
              <p class="eyebrow">{c["size"]}</p>
              <h2><a href="/collections/{c["id"]}">{c["name"]}</a></h2>
              <p>View and download the showroom catalogue PDF.</p>
              <p class="meta-row"><span>Catalogue</span><span>{c["file"]}</span></p>
              <a class="text-link" href="/collections/{c["id"]}">View collection
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
              </a>
            </div>
          </article>"""
        )
    return "\n".join(parts)


def build_panels() -> str:
    ids = [c["id"] for c in DATA]
    parts = []
    for c in DATA:
        others = [x for x in ids if x != c["id"]][:2]
        related = "\n".join(
            f'              <a href="/collections/{oid}">{next(d["name"] for d in DATA if d["id"] == oid)}</a>'
            for oid in others
        )
        desc = c.get("description") or "Shade codes are listed in the PDF. Availability is confirmed at the Mira Road East showroom."
        parts.append(
            f"""      <article class="collection-panel" id="{c["id"]}" data-name="{c["name"]}">
        <div class="detail-grid">
          <div class="detail-gallery detail-gallery--catalogue" data-lightbox-group>
{gallery_buttons(c)}
          </div>
          <div class="detail-copy">
            <h2 class="collection-name">{c["name"]}</h2>
            <p>{desc}</p>
            <dl class="spec-list">
              <div><dt>Format</dt><dd>{c["size"]}</dd></div>
              <div><dt>Catalogue</dt><dd>{c["file"]}</dd></div>
              <div><dt>Stock</dt><dd>Confirm in person or on a call</dd></div>
            </dl>
            <div class="catalogue-actions">
              <a class="btn btn--primary" href="{c["pdf"]}" target="_blank" rel="noopener">Open catalogue</a>
              <a class="btn btn--line" href="{c["pdf"]}" download>Download PDF</a>
            </div>
            <a class="btn btn--primary" data-enquire href="{wa_text(c["name"])}" target="_blank" rel="noopener">Enquire About This Collection</a>
            <div class="related">
{related}
            </div>
          </div>
        </div>
      </article>"""
        )
    return "\n\n".join(parts)


def build_css_selectors() -> str:
    # Attribute selectors — IDs such as "3d" are invalid as #3d in CSS.
    lines = [f'html[data-collection="{c["id"]}"] [id="{c["id"]}"],' for c in DATA]
    block = "".join(lines).rstrip(",")
    return f"""html[data-collection="all"] .collection-panel {{ display: block; }}
{block} {{ display: block; }}
html[data-collection="missing"] .collection-missing {{ display: block; }}
html:not([data-collection="all"]) .collection-name {{ display: none; }}"""


def tag_catalogue_images(html: str) -> str:
    by_id = {c["id"]: c for c in DATA}

    def repl(match: re.Match) -> str:
        tag = match.group(0)
        if "catalogue-img" in tag:
            return tag
        slug_m = re.search(r"/assets/images/catalogues/([a-z0-9-]+)-(?:cover|shot)", tag)
        if slug_m and slug_m.group(1) in by_id:
            c = by_id[slug_m.group(1)]
            w, h = int(c.get("cover_w") or 1800), int(c.get("cover_h") or 1273)
            tag = re.sub(r'\swidth="[^"]*"', f' width="{w}"', tag)
            tag = re.sub(r'\sheight="[^"]*"', f' height="{h}"', tag)
        if 'class="' in tag:
            return tag.replace('class="', 'class="catalogue-img ', 1)
        return tag.replace("<img ", '<img class="catalogue-img" ', 1)

    return re.sub(r'<img[^>]+/assets/images/catalogues/[^>]+>', repl, html)


def patch_file(path: Path, start: str, end: str, new: str):
    text = path.read_text()
    i = text.find(start)
    j = text.find(end, i)
    if i < 0 or j < 0:
        raise SystemExit(f"marker not found in {path}: {start!r}")
    path.write_text(text[:i] + new + text[j:])


def main():
    (ROOT / "assets/js/config.js").write_text(build_config_js())

    css = (ROOT / "assets/css/styles.css").read_text()
    css = re.sub(
        r"html\[data-collection=\"all\"\] \.collection-panel.*?html:not\(\[data-collection=\"all\"\]\) \.collection-name \{ display: none; \}",
        build_css_selectors(),
        css,
        count=1,
        flags=re.S,
    )
    (ROOT / "assets/css/styles.css").write_text(css)

    col = ROOT / "collection.html"
    text = col.read_text()
    text = re.sub(
        r"var known = \{[^}]+\};",
        build_known_js().strip(),
        text,
        count=1,
    )
    text = re.sub(
        r"var names = \{[^}]+\};",
        build_names_js().strip(),
        text,
        count=1,
        flags=re.S,
    )
    text = re.sub(
        r'lead\.textContent = "Demonstration category\. Ask the showroom for current availability\.";',
        'lead.textContent = "Open the catalogue PDF or enquire with the showroom for current availability.";',
        text,
    )
    text = re.sub(
        r'lead\.textContent = "That collection is not in the current demonstration catalogue\.";',
        'lead.textContent = "That collection is not listed on this site.";',
        text,
    )
    text = re.sub(
        r'heading\.textContent = "All collections";\s+lead\.textContent = "[^"]+";',
        'heading.textContent = "All collections";\n              lead.textContent = "Every catalogue is listed below. Open one to view the PDF.";',
        text,
        count=1,
    )
    col.write_text(text)

    patch_file(
        col,
        f'      <article class="collection-panel" id="{DATA[0]["id"]}"',
        '      <section class="collection-missing missing-panel">',
        build_panels() + "\n\n      ",
    )

    cols = ROOT / "collections.html"
    cols.write_text(
        re.sub(
            r'<p class="lede">\d+ showroom catalogues[^<]*</p>',
            f'<p class="lede">{COUNT} showroom catalogues from Gangavati Tiles. Open a collection to view or download the PDF, then confirm shades in person.</p>',
            cols.read_text(),
            count=1,
        )
    )
    cols.write_text(
        cols.read_text().replace(
            "<p class=\"demo-note\">Demonstration catalogue. Replace the names, images, finishes, and colour groups in the HTML and in <code>assets/js/config.js</code>. A size filter is omitted until genuine sizes are available.</p>\n",
            "",
        )
    )
    patch_file(cols, '        <div class="catalogue">\n', '        <div class="empty-state"', '        <div class="catalogue">\n' + build_catalogue_cards() + "\n        ")
    cols.write_text(cols.read_text().replace(f">{COUNT - 1} collections<", f">{COUNT} collections<").replace(">4 collections<", f">{COUNT} collections<"))

    # Sitemap
    urls = [
        "https://www.gangavatitiles.com/",
        "https://www.gangavatitiles.com/about",
        "https://www.gangavatitiles.com/collections",
    ]
    urls += [f'https://www.gangavatitiles.com/collections/{c["id"]}' for c in DATA]
    urls += [
        "https://www.gangavatitiles.com/inspiration",
        "https://www.gangavatitiles.com/contact",
    ]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    sm += "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm)

    # Contact form options
    contact = ROOT / "contact.html"
    opts = "\n".join(f"                  <option>{c['name']}</option>" for c in DATA)
    contact.write_text(
        re.sub(
            r"<option>Marble Look</option>.*?</option>\s*<option>Living Room</option>",
            opts + "\n                  <option>Living Room</option>",
            contact.read_text(),
            count=1,
            flags=re.S,
        )
    )

    # Homepage featured — replace featured section articles
    idx = ROOT / "index.html"
    featured = [c for c in DATA if c["id"] in ("book-match", "glame", "paper-matt")]
    if len(featured) < 3:
        featured = DATA[:3]
    feat_html = ""
    for i, c in enumerate(featured):
        flip = " is-flip" if i % 2 else ""
        feat_html += f"""        <article class="feature{flip} reveal">
          <a class="feature__media" href="/collections/{c["id"]}">
            {img(c["id"], c["name"] + " catalogue cover", "(min-width: 900px) 62vw, 100vw", lazy=True)}
          </a>
          <div class="feature__copy">
            <span class="feature__index">{i+1:02d}</span>
            <h3>{c["name"]}</h3>
            <p>{c.get("description") or (c["size"] + " catalogue. Browse shades in the PDF.")}</p>
            <a class="text-link" href="/collections/{c["id"]}">View collection
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
            </a>
          </div>
        </article>\n"""
    patch_file(
        idx,
        '        <article class="feature reveal">',
        '      </div>\n    </section>\n\n    <section class="statement">',
        feat_html,
    )
    idx.write_text(
        idx.read_text().replace(
            "These categories are placeholders for the showroom catalogue. Specifications will be added when product data is supplied.",
            f"{COUNT} catalogues are available at the showroom. Featured below; view all on the collections page.",
        )
    )

    hero_slugs = ["book-match", "light-dark", "glame"]
    for slide, slug in zip([90, 102, 114], hero_slugs):
        pass  # manual replacements below

    t = idx.read_text()
    replacements = [
        ("marble-white", "book-match", "Book Match catalogue"),
        ("marble-bath", "light-dark", "Light / Dark catalogue"),
        ("terrace", "glame", "Glame catalogue"),
        ("hero-interior", "endless-1", "Endless Vol. 1 catalogue"),
        ("space-living", "book-match", "Book Match tile reference"),
        ("space-bath", "paper-matt", "Paper Matt tile reference"),
        ("space-kitchen", "decor", "Decor tile reference"),
        ("space-outdoor", "3d", "3D tile reference"),
        ("space-commercial", "rico", "Rico tile reference"),
        ("pattern-floor", "light-dark", "Light / Dark tile reference"),
        ("wood-living", "carving-matt", "Carving Matt tile reference"),
        ("wood-planks", "matt", "Matt tile reference"),
        ("hero-bath", "endless-2", "Endless Vol. 2 tile reference"),
        ("inspire-kitchen-1", "glame", "Glame tile reference"),
        ("marble-floor", "light-dark", "Light / Dark tile detail"),
        ("stone-tiles", "dc-4x2", "DC 4×2 tile detail"),
    ]
    for old, slug, alt_hint in replacements:
        for suffix in ("-1800.webp", "-960.webp"):
            old_path = f"/assets/images/{old}{suffix}"
            new_path = cover_src(slug, 1800 if "1800" in suffix else 960)
            t = t.replace(old_path, new_path)
        # fix alts loosely per first occurrence patterns - use regex on img tags containing slug cover
    t = re.sub(
        r'imagesrcset="/assets/images/marble-white[^"]+"',
        f'imagesrcset="{cover_src("book-match", 960)} 960w, {cover_src("book-match", 1800)} 1800w"',
        t,
    )
    t = t.replace('href="/assets/images/marble-white-1800.webp"', f'href="{cover_src("book-match", 1800)}"')
    t = re.sub(
        r'alt="White marble walls and floor in a bright bathroom"',
        'alt="Book Match catalogue — tile reference"',
        t,
    )
    t = re.sub(
        r'alt="Grey marble bathroom with a freestanding bath"',
        'alt="Light / Dark catalogue — tile reference"',
        t,
        count=1,
    )
    t = re.sub(
        r'alt="Living room opening onto a timber deck"',
        'alt="Glame catalogue — tile reference"',
        t,
        count=1,
    )
    # Strip stock-photo alts and ensure catalogue images use contain-friendly markup.
    stock_alt = re.compile(
        r'alt="(?:Open living|Warm living|Bathroom with|Kitchen island|Indoor living|Long commercial|Sunlit|Kitchen with|Modern house|Commercial corridor|Reference bathroom|Dramatic grey)[^"]*"'
    )
    t = stock_alt.sub('alt="Catalogue preview from showroom PDF"', t)
    idx.write_text(t)

    # Hero slides — product previews from PDFs (not cover pages).
    for slug in hero_slugs:
        c = entry_for(slug)
        hero_img = img(
            c,
            f'{c["name"]} catalogue — tile preview',
            "100vw",
            stem="cover",
        )
        t = idx.read_text()
        pat = rf'(<article class="hero__slide[^"]*"[^>]*>\s*)<img[^>]+/assets/images/catalogues/{re.escape(slug)}-cover[^>]+>'
        t, n = re.subn(pat, rf"\1{hero_img}", t, count=1)
        if n:
            idx.write_text(t)

    for page in (
        ROOT / "index.html",
        ROOT / "collections.html",
        ROOT / "collection.html",
        ROOT / "inspiration.html",
        ROOT / "about.html",
    ):
        page.write_text(tag_catalogue_images(page.read_text()))

    print("applied", COUNT, "collections")


if __name__ == "__main__":
    main()