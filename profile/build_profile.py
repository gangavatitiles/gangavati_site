#!/usr/bin/env python3
"""Build the company profile (navy, ivory and gold, matching the website).

  python profile/build_profile.py

Writes profile/company-profile.html, then prints it to
profile/Gangavati-Tiles-Company-Profile.pdf with Chrome or Edge in headless mode.
Text is taken from the original company profile; contact details match the website.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HTML = HERE / "company-profile.html"
PDF = HERE / "Gangavati-Tiles-Company-Profile.pdf"

PHONE = "+91 91673 43708"
EMAIL = "aditya@gangavatitiles.co.in"
INSTAGRAM = "@gangavati_tilesmumbai"
SHOWROOM = "Shop No.6, New Poonam Regency CHS, MTNL Rd, nr. DCB Bank, Sai Baba Nagar, Mira Road East, Mira Bhayandar, Maharashtra 401107"
HEAD_OFFICE = "Near Sunheart Display, Commercial Plot No. 1, NH 27, Dhuva, Morbi - 363621, Gujarat, India"
LOGO = "../assets/images/logo.png"
COVER_PHOTO = "../assets/images/collections/glame/room-01-800.webp"
BACK_PHOTO = "../assets/images/collections/marble/room-01-800.webp"

STATS = [("20+", "Years of expertise"), ("12K+", "Sq. ft. display area"), ("200+", "Skilled team members"),
         ("2500+", "Happy customers"), ("1000+", "Design variants available"), ("33+", "Product categories")]
VALUES = [("quality", "Quality first", "Crafted with precision, for durability and a flawless finish."),
          ("innovation", "Innovation driven", "Modern designs and patterns for how spaces are built today."),
          ("customer", "Customer satisfaction", "A range and a service shaped around what customers need."),
          ("sustain", "Sustainability focus", "A commitment to eco-friendly practices in how we work."),
          ("trust", "Integrity and trust", "A name built on trust and craftsmanship."),
          ("afford", "Affordability with excellence", "Premium quality without compromise on price.")]
ICONS = {
    "quality": '<path d="M12 3l2.2 1.6 2.700-.1.900 2.600 2.200 1.600-.800 2.600.800 2.600-2.200 1.600-.900 2.600-2.700-.100L12 21l-2.200-1.600-2.700.100-.900-2.600-2.200-1.600.800-2.600-.800-2.600 2.200-1.600.900-2.600 2.700.100z"/><path d="M9 12l2 2 4-4"/>',
    "innovation": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.500 10.900c.600.500 1 1.200 1 2V16h5v-.100c0-.800.400-1.500 1-2A6 6 0 0 0 12 3z"/>',
    "customer": '<path d="M7 11v9H4v-9zM7 11l4-7c1.400 0 2.300 1 2 2.500L12.500 10H18a2 2 0 0 1 2 2.300l-1 6A2 2 0 0 1 17 20H7"/>',
    "sustain": '<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14zM5 19c2-4 5-7 9-9"/>',
    "trust": '<path d="M12 3l7 3v5c0 4.500-3 8.300-7 10-4-1.700-7-5.500-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "afford": '<circle cx="12" cy="12" r="9"/><path d="M9 8h6M9 11h6M9 8c4 0 4 6 0 6l5 4"/>',
}
PRODUCTS = [("vitrified", "Vitrified Tiles", ["1200×1800 mm", "800×1600 mm", "600×1200 mm"]),
            ("full-body", "Full Body", ["600×600 mm"]),
            ("double-charged", "Double Charged", ["600×600 mm"]),
            ("ceramic-wall", "Ceramic Wall Tiles", ["300×600 mm"]),
            ("floor", "Floor Tiles", ["600×600 mm"]),
            ("kitchen-sink", "Kitchen Sink", [])]
PARTNERS = ["Kiyaan Ceramics", "Mozilla", "Suncore Tiles"]

CSS = """
@page { size: 8.5in 11in; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
:root {
  --navy: #12283d; --navy-deep: #0f2437; --ivory: #f5f1e8; --gold: #c9a96e; --gold-ink: #7d6232;
  --brand: #1b5080; --text: #12283d; --muted: #55626e; --line: rgba(18, 40, 61, 0.14);
  --serif: "Cormorant Garamond", Georgia, serif; --sans: "Outfit", "Segoe UI", sans-serif;
  --mx: 0.85in;
}
html, body { margin: 0; padding: 0; }
body { font-family: var(--sans); font-weight: 300; color: var(--text); font-variant-numeric: lining-nums; }
.page { position: relative; width: 8.5in; height: 11in; overflow: hidden; page-break-after: always; break-after: page; background: var(--ivory); }
.page:last-child { page-break-after: auto; break-after: auto; }
.pad { padding: 0.9in var(--mx) 0; }
h1, h2, h3 { font-family: var(--serif); font-weight: 500; letter-spacing: -0.01em; line-height: 1.04; margin: 0; }
h2 { font-size: 33pt; }
h3 { font-size: 20pt; }
p { margin: 0; line-height: 1.65; font-size: 10.5pt; color: var(--muted); }
.eyebrow { display: flex; align-items: center; gap: 9pt; margin-bottom: 10pt; font-size: 7.5pt; line-height: 1; font-weight: 500; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold-ink); }
.eyebrow::before { content: ""; flex: none; width: 26pt; height: 0.75pt; background: var(--gold-ink); }
.navy { background: radial-gradient(7in 4in at 12% 0%, rgba(27, 80, 128, 0.75), transparent 70%), var(--navy-deep); color: #f4efe6; }
.navy p { color: #b9c9d8; }
.navy .eyebrow { color: var(--gold); }
.navy .eyebrow::before { background: var(--gold); }
.logo { display: block; filter: brightness(0) invert(0.94) sepia(0.12); }
.gap { margin-top: 0.42in; }
.lead { margin-top: 12pt; font-size: 11pt; color: var(--text); }

/* page footer: same position on every page */
.foot { position: absolute; left: var(--mx); right: var(--mx); bottom: 0.42in; display: flex; justify-content: space-between; align-items: baseline; padding-top: 7pt; border-top: 0.75pt solid var(--line); font-size: 7.5pt; line-height: 1; letter-spacing: 0.16em; text-transform: uppercase; color: var(--muted); }
.foot b { font-weight: 500; color: var(--gold-ink); }
.navy .foot, .product .foot { border-color: rgba(244, 239, 230, 0.22); color: #b9c9d8; }
.navy .foot b, .product .foot b { color: var(--gold); }

/* quiet label running up the outer edge of the ivory pages */
.side { position: absolute; right: 0.3in; top: 2.2in; writing-mode: vertical-rl; font-size: 6.5pt; font-weight: 500; letter-spacing: 0.32em; text-transform: uppercase; color: rgba(18, 40, 61, 0.36); }

/* tile wall: one photo laid as a grid of tiles, as on the website */
.wall { display: grid; gap: 4pt; }
.wall i { display: block; border-radius: 2pt; background-image: var(--img); background-repeat: no-repeat; box-shadow: inset 0 0 0 0.5pt rgba(244, 239, 230, 0.18); }
.wall-6x4 { grid-template-columns: repeat(6, 1fr); grid-template-rows: repeat(4, 1fr); }
.wall-6x4 i { background-size: calc(600% + 20pt) calc(400% + 12pt); background-position: calc(var(--c) / 5 * 100%) calc(var(--r) / 3 * 100%); }
.wall-8x2 { grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(2, 1fr); }
.wall-8x2 i { background-size: calc(800% + 28pt) calc(200% + 4pt); background-position: calc(var(--c) / 7 * 100%) calc(var(--r) * 100%); }

/* covers */
.cover .floor { position: absolute; left: -60%; right: -60%; bottom: -4%; height: 46%; background-image: linear-gradient(rgba(201, 169, 110, 0.6) 1.6pt, transparent 1.6pt), linear-gradient(90deg, rgba(201, 169, 110, 0.6) 1.2pt, transparent 1.2pt); background-size: 0.95in 0.95in; transform: perspective(5in) rotateX(60deg); transform-origin: center bottom; -webkit-mask-image: linear-gradient(to top, #000, transparent 85%); mask-image: linear-gradient(to top, #000, transparent 85%); opacity: 0.6; }
.cover .inner { position: absolute; inset: 0; padding: 0.9in 0.95in 0.9in; display: flex; flex-direction: column; }
.front .inner, .back .inner { align-items: center; text-align: center; }
.front .logo { width: 2.3in; }
.front .wall { position: absolute; top: 2.45in; left: 0.95in; right: 0.95in; height: 4.05in; }
.front .title { margin-top: auto; width: 100%; }
.front h1 { font-size: 60pt; line-height: 0.96; color: #f4efe6; }
.front h1 em { font-style: italic; color: var(--gold); }
.front .sub { margin-top: 14pt; font-size: 8.5pt; font-weight: 500; letter-spacing: 0.28em; text-transform: uppercase; color: var(--gold); }
.front .strip { margin-top: 0.5in; padding-top: 12pt; border-top: 0.75pt solid rgba(201, 169, 110, 0.6); font-size: 8pt; font-weight: 500; letter-spacing: 0.24em; text-transform: uppercase; color: #f4efe6; }

/* overview + directors */
.ticks { list-style: none; margin: 14pt 0 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 7pt 22pt; }
.ticks li { position: relative; padding-left: 16pt; font-size: 9.5pt; line-height: 1.45; color: var(--text); }
.ticks li::before { content: ""; position: absolute; left: 0; top: 4.5pt; width: 7pt; height: 3.5pt; border-left: 1.2pt solid var(--gold-ink); border-bottom: 1.2pt solid var(--gold-ink); transform: rotate(-45deg); }
.directors { display: grid; grid-template-columns: 1fr 1fr; gap: 0.3in; }
.director { display: flex; flex-direction: column; background: #fff; border: 0.75pt solid var(--line); border-radius: 12pt; padding: 0.2in; }
.director img { display: block; width: 100%; height: 3.25in; object-fit: cover; object-position: center 12%; border-radius: 8pt; }
.director h3 { margin-top: 12pt; }
.director .role { margin-top: 4pt; font-size: 7pt; line-height: 1; font-weight: 500; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold-ink); }
.director p.q { margin-top: 10pt; padding-top: 10pt; border-top: 0.75pt solid var(--line); font-size: 9.2pt; line-height: 1.6; }

/* values: six tiles laid as a checkerboard, navy and white in turn */
.values { list-style: none; margin: 0.24in 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 5pt; padding: 5pt; background: var(--gold); border-radius: 12pt; counter-reset: v; }
.values li { counter-increment: v; position: relative; overflow: hidden; height: 1.62in; padding: 0.2in 0.2in 0.18in; display: flex; flex-direction: column; justify-content: flex-end; background: #fff; border-radius: 8pt; }
.values li:nth-child(odd) { background: radial-gradient(2.4in 1.6in at 100% 0%, rgba(27, 80, 128, 0.8), transparent 70%), var(--navy-deep); }
.values li::before { content: counter(v, decimal-leading-zero); position: absolute; top: 0.02in; right: 0.14in; font-family: var(--serif); font-size: 46pt; line-height: 1; color: transparent; -webkit-text-stroke: 0.75pt var(--gold); opacity: 0.6; }
.values svg { position: absolute; top: 0.2in; left: 0.2in; width: 0.34in; height: 0.34in; padding: 0.07in; box-sizing: content-box; border: 0.75pt solid var(--gold); border-radius: 50%; color: var(--gold-ink); }
.values li:nth-child(odd) svg { color: var(--gold); }
.values h4 { margin: 0; font-family: var(--serif); font-weight: 500; font-size: 15.5pt; line-height: 1.08; color: var(--text); }
.values li:nth-child(odd) h4 { color: #f4efe6; }
.values p { margin-top: 4pt; font-size: 7.8pt; line-height: 1.45; color: var(--muted); }
.values li:nth-child(odd) p { color: #b9c9d8; }

/* navy band that closes an ivory page */
.close { position: absolute; left: 0; right: 0; bottom: 0; padding: 0.42in var(--mx) 0; }
.close blockquote { margin: 0; font-family: var(--serif); font-weight: 500; font-size: 24pt; line-height: 1.14; color: #f4efe6; }
.close blockquote em { font-style: italic; color: var(--gold); }
.close .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4in; align-items: start; }
.close h3 { font-size: 27pt; color: #f4efe6; }
.close .big { margin-bottom: 4pt; font-family: var(--serif); font-size: 17pt; line-height: 1.2; color: #f4efe6; }
.close p { font-size: 9.5pt; }

/* mission / stats */
.duo { display: grid; grid-template-columns: 1fr 1fr; gap: 0.2in; }
.card { position: relative; overflow: hidden; padding: 0.3in; border-radius: 12pt; background: #fff; border: 0.75pt solid var(--line); }
.card.navy { border-color: transparent; background: radial-gradient(4in 2.4in at 100% 0%, rgba(27, 80, 128, 0.75), transparent 70%), var(--navy-deep); }
.card h3 { margin-bottom: 8pt; font-size: 22pt; }
.card.navy h3 { color: #f4efe6; }
.card p { font-size: 9.8pt; }
.card .n { position: absolute; top: 0; right: 12pt; font-family: var(--serif); font-size: 70pt; line-height: 1; color: transparent; -webkit-text-stroke: 0.75pt var(--gold); opacity: 0.5; }
.stats { list-style: none; margin: 0.22in 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); border-top: 0.75pt solid rgba(244, 239, 230, 0.16); }
.stats li { padding: 0.19in 0.12in 0.17in 0; border-bottom: 0.75pt solid rgba(244, 239, 230, 0.16); }
.stats li:nth-child(n + 4) { border-bottom: 0; }
.stats li:not(:nth-child(3n + 1)) { padding-left: 0.2in; border-left: 0.75pt solid rgba(244, 239, 230, 0.16); }
.stats strong { display: block; font-family: var(--serif); font-weight: 500; font-size: 42pt; line-height: 1; color: var(--gold); }
.stats span { display: block; margin-top: 7pt; font-size: 7pt; line-height: 1.3; font-weight: 500; letter-spacing: 0.18em; text-transform: uppercase; color: #b9c9d8; }

/* range pages */
.product { background: var(--navy-deep); }
.product img.bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.product::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(15, 36, 55, 0.55) 0%, rgba(15, 36, 55, 0) 22%, rgba(15, 36, 55, 0) 48%, rgba(15, 36, 55, 0.94) 100%); }
.product .top { position: absolute; z-index: 1; top: 0.6in; left: var(--mx); right: var(--mx); display: flex; flex-direction: column; align-items: center; gap: 9pt; }
.product .top img { width: 1.25in; }
.product .top span { font-size: 7.5pt; line-height: 1; font-weight: 500; letter-spacing: 0.22em; text-transform: uppercase; color: var(--gold); }
.product .row { position: absolute; z-index: 1; left: var(--mx); right: var(--mx); bottom: 1in; display: flex; align-items: flex-end; justify-content: space-between; gap: 0.3in; color: #f4efe6; }
.product h2 { font-size: 46pt; line-height: 1; color: #f4efe6; }
.product .num { margin-bottom: 6pt; font-family: var(--serif); font-size: 15pt; line-height: 1; color: var(--gold); }
.product .foot { z-index: 1; }
/* tile sizes drawn to one scale */
.dims { display: flex; align-items: flex-end; gap: 12pt; }
.dims div { display: flex; flex-direction: column; gap: 5pt; font-size: 6.5pt; line-height: 1; font-weight: 500; letter-spacing: 0.14em; text-transform: uppercase; white-space: nowrap; color: #f4efe6; }
.dims b { display: block; border: 0.9pt solid var(--gold); background: rgba(244, 239, 230, 0.1); }

/* clients */
.logos { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.14in; margin-top: 0.28in; }
.logos div { display: flex; align-items: center; justify-content: center; height: 1.3in; padding: 0.16in; overflow: hidden; background: #fff; border: 0.75pt solid var(--line); border-radius: 12pt; font-family: var(--serif); font-size: 15pt; color: var(--muted); }
.logos img { display: block; width: auto; height: auto; max-width: 1.3in; max-height: 0.82in; object-fit: contain; }
.chips { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 7pt; }
.back .chips { justify-content: center; }
.chips li { padding: 7pt 14pt; border: 0.75pt solid var(--gold); border-radius: 999pt; font-size: 9pt; line-height: 1; font-weight: 500; color: var(--gold-ink); }
.navy .chips li { color: var(--gold); }

/* back cover */
.back .logo { width: 2.1in; }
.back h2 { margin-top: 0.5in; font-size: 42pt; color: #f4efe6; }
.back .wall { align-self: stretch; margin: 0.45in -0.95in 0; height: 2.1in; }
.contact { width: 100%; margin-top: 0.45in; display: grid; grid-template-columns: 1fr 1fr; gap: 0.3in; }
.label { margin: 0 0 7pt; font-size: 7.5pt; line-height: 1; font-weight: 500; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold); }
.contact p:not(.label) { font-size: 10pt; color: #f4efe6; }
.reach { width: 100%; margin-top: 0.32in; padding-top: 0.24in; border-top: 0.75pt solid rgba(244, 239, 230, 0.16); display: grid; grid-template-columns: 1fr 1fr; gap: 0.3in; }
.reach p { font-family: var(--serif); font-size: 17pt; line-height: 1.2; color: #f4efe6; }
.reach p.small { margin-top: 4pt; font-family: var(--sans); font-size: 9pt; color: #b9c9d8; }
.back .assoc { margin-top: auto; }
"""

SIDE = '<span class="side">Gangavati Tiles · Crafted for inspired living</span>'


def foot(n, label="Company profile"):
    return f'<div class="foot"><span>Gangavati Tiles · {label}</span><b>{n:02d}</b></div>'


def wall(cols, rows, image):
    tiles = "".join(f'<i style="--c:{c};--r:{r}"></i>' for r in range(rows) for c in range(cols))
    return f'<div class="wall wall-{cols}x{rows}" style="--img:url({image})">{tiles}</div>'


def dims(sizes):
    """Outline boxes drawn to one scale (1.1in per metre), as in the original profile."""
    boxes = []
    for label in sizes:
        w, h = (int(x) for x in label.replace(" mm", "").split("×"))
        if (w, h) == (300, 600):
            w, h = 600, 300            # wall tiles are shown lying on their side
        boxes.append(f'<div>{label}<b style="width:{w * 0.0011:.3f}in;height:{h * 0.0011:.3f}in"></b></div>')
    return '<div class="dims">' + "".join(boxes) + "</div>" if boxes else ""


def build_html():
    pages = []

    pages.append(f'''<section class="page navy cover front">
  <div class="floor"></div>
  {wall(6, 4, COVER_PHOTO)}
  <div class="inner">
    <img class="logo" src="{LOGO}" alt="Gangavati Tiles">
    <div class="title">
      <h1>Crafted for <em>Inspired</em> Living</h1>
      <p class="sub">Company profile · Manufacturer and retailer</p>
      <p class="strip">Wall &nbsp;|&nbsp; Floor &nbsp;|&nbsp; Vitrified &nbsp;|&nbsp; Elevation &nbsp;|&nbsp; Bathroom &nbsp;|&nbsp; Sinks</p>
    </div>
  </div>
</section>''')

    pages.append(f'''<section class="page"><div class="pad">
  <p class="eyebrow">Company overview</p>
  <h2>A trusted name in tiles, across India.</h2>
  <p class="lead">Gangavati Tiles is a well-known brand in India's ceramics industry. We offer a wide range of tiles, including floor tiles, wall tiles, and bathroom tiles. We have established ourselves as a trusted brand, known for our commitment to quality, innovation, and customer satisfaction.</p>
  <ul class="ticks">
    <li>High-quality products with modern designs and patterns</li>
    <li>Durable, long-lasting tiles with an excellent finish</li>
    <li>A wide range to suit various tastes and preferences</li>
    <li>Affordable pricing without compromising on quality</li>
    <li>A strong distribution network across India</li>
  </ul>
  <p class="eyebrow gap">Directors' message</p>
  <div class="directors">
    <div class="director">
      <img src="../assets/images/team/mansukh-patel.webp" alt="Mr. Mansukh Patel">
      <h3>Mr. Mansukh Patel</h3><p class="role">Director</p>
      <p class="q">At Gangavati Tiles, our vision is to bring innovation and elegance into every space. With a strong focus on quality and design, we aim to create tiles that not only last long but also inspire beauty in every corner.</p>
    </div>
    <div class="director">
      <img src="../assets/images/team/aditya-hirpara.webp" alt="Mr. Aditya Hirpara">
      <h3>Mr. Aditya Hirpara</h3><p class="role">Director</p>
      <p class="q">Our journey has always been driven by trust, craftsmanship, and customer satisfaction. We are proud to offer products that reflect excellence and affordability, making Gangavati Tiles a trusted name across India.</p>
    </div>
  </div>
</div>{SIDE}{foot(2)}</section>''')

    values = "".join(
        f'<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICONS[key]}</svg><h4>{title}</h4><p>{text}</p></li>'
        for key, title, text in VALUES)
    pages.append(f'''<section class="page"><div class="pad">
  <p class="eyebrow">Why choose us</p>
  <h2>Quality, innovation, and customer satisfaction.</h2>
  <p class="lead">Our tiles are crafted with precision, offering durability, a flawless finish, and modern designs that enhance any space. We provide a diverse range of stylish yet affordable tiles, ensuring premium quality without compromise.</p>
  <p style="margin-top:10pt;">With a strong distribution network across India and a commitment to eco-friendly practices, we make high-quality tiles accessible to all.</p>
  <p class="eyebrow gap">Core values</p>
  <h2 style="font-size:27pt;">What we stand for</h2>
  <ul class="values">{values}</ul>
</div>{SIDE}
<div class="close navy" style="height:2.35in;">
  <blockquote>Choose Gangavati Tiles for <em>elegance</em>, reliability, and excellence in every tile.</blockquote>
  {foot(3)}
</div></section>''')

    stats = "".join(f"<li><strong>{n}</strong><span>{label}</span></li>" for n, label in STATS)
    pages.append(f'''<section class="page"><div class="pad">
  <div class="duo">
    <div class="card navy"><span class="n">01</span><p class="eyebrow">Mission</p><h3>Tiles that redefine spaces.</h3>
      <p>Our mission is to craft high-quality, stylish, and durable tiles that redefine spaces with innovation and excellence. We are committed to modern designs, superior craftsmanship, and affordability, while ensuring customer satisfaction and sustainability.</p></div>
    <div class="card"><span class="n">02</span><p class="eyebrow">Vision</p><h3>A leading name in ceramics.</h3>
      <p>To be a leading and globally recognised brand in the ceramics industry, setting new benchmarks in quality, design, and innovation, with tiles that blend aesthetics, durability, and sustainability.</p></div>
  </div>
  <p class="eyebrow gap">Tiles crafted for modern living</p>
  <h2 style="font-size:27pt;">Every tile a blend of quality, performance, and design.</h2>
  <p class="lead">We understand the thought and creativity that go into visualising a perfect space. Using premium raw materials and advanced manufacturing techniques, our tiles transform concepts into stunning realities. Whether for residential or commercial use, interiors or exteriors, our tiles offer lasting durability and timeless appeal.</p>
</div>{SIDE}
<div class="close navy" style="height:4.05in;">
  <p class="eyebrow">Strength and statistics</p>
  <ul class="stats">{stats}</ul>
  {foot(4)}
</div></section>''')

    for i, (slug, title, sizes) in enumerate(PRODUCTS, start=5):
        pages.append(f'''<section class="page product">
  <img class="bg" src="assets/{slug}.jpg" alt="">
  <div class="top"><img class="logo" src="{LOGO}" alt=""><span>Our range</span></div>
  <div class="row"><div><p class="num">{i - 4:02d} / {len(PRODUCTS):02d}</p><h2>{title}</h2></div>{dims(sizes)}</div>
  {foot(i, "Our range")}
</section>''')

    logos = "".join(f'<div><img src="assets/client-{n:02d}.png" alt=""></div>' for n in range(1, 12)) + "<div>Murlidhar</div>"
    partners = "".join(f"<li>{p}</li>" for p in PARTNERS)
    pages.append(f'''<section class="page"><div class="pad">
  <p class="eyebrow">Our valuable clients</p>
  <h2>Builders and developers we work with.</h2>
  <div class="logos">{logos}</div>
  <p class="eyebrow gap">We are associated with</p>
  <ul class="chips">{partners}</ul>
</div>{SIDE}
<div class="close navy" style="height:3.05in;">
  <div class="cols">
    <div><p class="eyebrow">Visit the showroom</p><h3>See the tiles in person.</h3></div>
    <div><p class="big">{PHONE}</p><p>{SHOWROOM}</p></div>
  </div>
  {foot(11)}
</div></section>''')

    pages.append(f'''<section class="page navy cover back">
  <div class="floor"></div>
  <div class="inner">
    <img class="logo" src="{LOGO}" alt="Gangavati Tiles">
    <h2>Crafted for inspired living.</h2>
    {wall(8, 2, BACK_PHOTO)}
    <div class="contact">
      <div><p class="label">Showroom · Mira Road, Mumbai</p><p>{SHOWROOM}</p></div>
      <div><p class="label">Head office · Morbi, Gujarat</p><p>{HEAD_OFFICE}</p></div>
    </div>
    <div class="reach">
      <div><p>{PHONE}</p><p class="small">Call or WhatsApp</p></div>
      <div><p>{EMAIL}</p><p class="small">Instagram {INSTAGRAM}</p></div>
    </div>
    <div class="assoc"><p class="label">We are associated with</p><ul class="chips">{partners}</ul></div>
  </div>
</section>''')

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Gangavati Tiles — Company Profile</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Outfit:wght@300;400;500&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
{chr(10).join(pages)}
</body></html>
'''


def find_browser():
    for path in (r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                 r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
                 r"C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe"):
        if Path(path).exists():
            return path
    return None


def main():
    HTML.write_text(build_html(), encoding="utf-8")
    browser = find_browser()
    if not browser:
        print("Wrote", HTML, "- open it in a browser and print to PDF (no Chrome or Edge found).")
        return 1
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=15000", f"--print-to-pdf={PDF}", HTML.as_uri()],
                   check=True, capture_output=True, timeout=180)
    print("Wrote", PDF, f"({PDF.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
