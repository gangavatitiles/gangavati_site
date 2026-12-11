# Gangavati Tiles

A static showroom website built with HTML, CSS, and vanilla JavaScript. There is no build step.

The production domain in canonical links, Open Graph tags, `robots.txt`, and `sitemap.xml` is a placeholder: `https://www.gangavatitiles.com`. Replace it before launch. It was not supplied with the project.

## Preview locally

From this folder:

```bash
python3 serve.py
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080). The address bar uses page names:

- `/` home
- `/about`
- `/collections`
- `/collections/marble-look`
- `/inspiration`
- `/contact`

`serve.py` is a small Python server with no extra packages. It serves the HTML files at those names and redirects old `about.html` style addresses. `python3 -m http.server` will not do that.

## Deploy

Upload the folder to a static host. Do not run a compiler. Point the host at this directory so `index.html` is the default document.

Apache reads `.htaccess`. Netlify and Cloudflare Pages read `_redirects`. Vercel reads `vercel.json`. All three map the same names as `serve.py`.

Do not change DNS or publish to a live domain unless you mean to.

## Update the business details

Edit `assets/js/config.js` for the phone, WhatsApp number, address, hours, email, social links, form endpoint, and production URL.

Also update the same details where they are written in the HTML, so the site still reads correctly if JavaScript does not run:

- Address, phone, and hours in each page footer
- WhatsApp links (`https://wa.me/919167343708`)
- The contact page and homepage visit block
- LocalBusiness JSON-LD on `index.html` and `contact.html`

Leave `email` and `hours` empty until real values exist. See "Social links" below for the footer icons.

`formEndpoint` stays empty on purpose. The contact form explains that it is not connected and will not pretend a message was sent. When a real HTTPS endpoint exists, set `formEndpoint` to that URL. Do not put secret keys in this repository.

WhatsApp enquiry links turn on only when `whatsapp` contains digits.

## Replace the logo

The logo is two-colour: blue (or white on dark backgrounds) with a gold bottom bar and a gold "TILES".

- `assets/images/logo-light.png` is white and gold, for the navy header, footer and company profile.
- `assets/images/logo-colour.png` is blue and gold, for light backgrounds.
- `assets/images/logo.png` is the earlier single-colour blue file the other two were made from.

To replace it, supply transparent PNGs with the same names. Favicon files are `favicon.ico`, `favicon.png` and `assets/images/apple-touch-icon.png`.

## Replace imagery

Photographs are Unsplash references for layout and atmosphere. They are not photographs of the Gangavati showroom or of completed projects. Each page says so where a visitor might assume otherwise.

Files live in `assets/images/` as `-960.webp` and `-1800.webp` pairs. `og-cover.jpg` is the social preview.

Unsplash photo IDs used:

| File | Unsplash ID |
|---|---|
| marble-bath | photo-1701251786408-d0320ecaad8d |
| marble-white | photo-1759223607861-f0ef3e617739 |
| marble-floor | photo-1656646523907-97b094c7e63a |
| stone-tiles | photo-1565535068096-76c74f9a5338 |
| pattern-floor | photo-1767554261805-95185e9ecf87 |
| wood-planks | photo-1513694203232-719a280e022f |
| wood-living | photo-1551298370-9d3d53740c72 |
| terrace | photo-1600585152915-d208bec867a1 |
| hero-interior | photo-1600607687939-ce8a6c25118c |
| hero-living | photo-1600210492486-724fe5c67fb0 |
| hero-bath | photo-1552321554-5fefe8c9ef14 |
| space-living | photo-1618221195710-dd6b41faaea6 |
| space-bath | photo-1620626011761-996317b8d101 |
| space-kitchen | photo-1556912173-46c336c7fd55 |
| space-outdoor | photo-1600585153490-76fb20a32601 |
| space-commercial | photo-1497366216548-37526070297c |
| inspire-kitchen-1 | photo-1600489000022-c2086d79f9d4 |
| inspire-bath-1 | photo-1584622650111-993a426fbf0a |
| about-interior | photo-1600210491369-e753d80a41f3 |

Images are used under the [Unsplash License](https://unsplash.com/license).

## Catalogue pictures

PDFs live in `assets/tiles_collections/`. The pictures on the site are taken straight out of those PDFs:

```bash
python scripts/build_images.py
python scripts/apply_images.py
```

`build_images.py` needs only `pypdf`, `Pillow` and `numpy`. For each PDF it saves room scenes and single tile designs to `assets/images/collections/<collection>/` and lists them in `assets/gallery.json`. Tile designs are cropped to the tile faces, so the shade code above and the finish and size text below are left out. Index pages (grids of small swatches with names) are never used.

`apply_images.py` puts those pictures into the pages: the home hero and sections, the collection cards, the gallery on each collection page, the inspiration page and the about page.

The newer catalogues in `assets/tiles_collections/2026/` are compressed copies. Their pictures were prepared separately, and `build_images.py` leaves their folders and gallery entries as they are.

To change which room scene is used for the hero, a space card or a collection cover, edit `scripts/image_picks.json` (collection and PDF page number) and run both commands again.

The room scenes are renders from the manufacturer's catalogues. They are not photographs of the Gangavati showroom or of completed projects, and the captions say so.

`scripts/build_catalogue.py` and `scripts/apply_catalogue.py` are the older pipeline. They need poppler, and `apply_catalogue.py` rewrites `config.js`, so re-enter the social links after running it.

The 300×600 ceramic wall catalogues in `assets/tiles_collections/300x600/` are compressed copies too. Each collection has a `category` in `assets/catalogue.json` and a matching `data-category` on its card, which drives the Category filter and the home page's "Shop by category" section.

The Suncore sink pages (`sink-*`) share one compressed PDF in `assets/tiles_collections/sinks/`; their size tables are written into `collection.html`.

## Social links

The footer shows Instagram and Facebook icons. Put the profile addresses in `social` in `assets/js/config.js`. An icon with no address does nothing when clicked.

## Theme

The site has one theme: navy bands (header, hero, page tops, statement, footer) over ivory pages, with antique gold as the accent and the logo blue for links. There is no theme switch.

The navy bands are listed under "Navy bands" in the stylesheet. That rule re-points the colour variables, so anything placed inside a band picks up light-on-navy colours automatically.

All colours, font sizes, letter spacing, and corner radii are variables at the top of `assets/css/styles.css`. Change a value there and it applies everywhere; do not hardcode sizes or colours in individual rules.

`assets/js/theme-init.js` runs before CSS and only marks that scripts are on.

## Missing real assets

- Confirmed opening hours
- Email address
- Social profile URLs
- Showroom photography
- Real collection names, sizes, finishes, and prices if you choose to publish them
- A connected enquiry endpoint
- The production website address
