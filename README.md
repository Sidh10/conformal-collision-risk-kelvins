# EDI-1 showcase

A full-screen, offline web page that tells the EDI-1 story in six chapters
around a 3D Earth, then a limits screen and a closing screen.

Milestone 2 (current): real content for every chapter. Every number on screen
is rendered from `public/data/showcase-data.json` and shows its source file on
hover or keyboard focus. Chapter 5 is interactive (model and a 3-stop coverage
target, 80/90/95%); chapter 6 has an alert-budget slider. Screenshots:
`docs/screenshots/m2` (desktop 1920x1080 and phone 390x844).

## Presenting offline (double-click)

Double-click **`start-showcase.bat`**. It builds the site if `dist/` is
missing or older than the sources (`scripts/needs-build.mjs`), serves `dist/`
on `http://localhost:4173` with a tiny dependency-free server
(`scripts/serve.mjs`, no internet needed), and opens Chrome (or Edge) full
screen in a fresh profile. Close the black window to stop the server. Needs
Node.js on the laptop; without it the launcher opens the fallback video.

The launcher starts Chrome with `--force-high-performance-gpu`, which on this
laptop moves WebGL from the Intel UHD to the RTX 3050 (checked 2026-12-09 via
the WebGL renderer string).

Layout scales like a slide: 16 px root at 1920x1080 and the same proportions at
1280x720, 1366x768 or a 125-150% scaled laptop display, so a projector at a
lower resolution shows the same picture.

Fallback video: `docs/fallback.webm` (1920x1080, 30 fps, all 8 screens in
presenter mode). Re-record after content changes with
`node scripts/serve.mjs --port 4199` and then `node scripts/record-fallback.mjs`.

## Deploying later (unlisted by default)

The build is plain static files with relative paths (`base: './'`), so `dist/`
works from any folder, on Vercel, or on GitHub Pages under a sub-path.

- **Unlisted switch:** `index.html` carries `<meta name="robots" content="noindex, nofollow">`.
  Delete that one line when the site should appear in search engines.
- **Link previews:** title, description, Open Graph and Twitter tags are in
  `index.html`, with a 1200x630 image at `public/og-image.png` (render it again
  with `?og` at a 1200x630 viewport). Most chat apps need an absolute image URL:
  replace `./og-image.png` with the full address once the site has one.
- No remote, account or deploy has been set up.

## Run (development)

```
npm install
npm run dev        # development server
npm run build      # static build in dist/ (works offline; base path is relative)
npm run preview    # serve dist/ on http://localhost:4173
```

## Keys

| Key | Action |
| --- | --- |
| Right, Page Down | next screen (camera moves, page scrolls at a fixed pace) |
| Space / Shift+Space | next / previous screen |
| Left, Page Up | previous screen |
| Home, End | first / last screen |
| 1 to 6 | jump to a chapter |
| B or . | blank the screen (any key brings it back); most clickers send one of these |
| L | toggle low-power mode (bloom off, half the satellites, DPR 1) |

The mouse cursor hides after 2.5 s without movement.

Low-power mode also switches on by itself after 3 seconds under 40 fps, and on
touch phones. URL flags for diagnostics: `?noauto` (no automatic low power),
`?ms=4` (MSAA samples in the post-processing buffer, default 0),
`?off=earth,sats,story,stars,post` (switch scene parts off).

## Data

`public/data/showcase-data.json` is the only source of result numbers. It is
written by `scripts/export_showcase_data.py` (standard library only):

```
python -I scripts/export_showcase_data.py
```

The script reads the saved CSV tables and never runs a model. The tables are
gitignored in the live research repo, so it reads them from the frozen copy in
`../Project/reports/tables` after checking each one's SHA-256 against
`E:/EDI-1/repo/reports/manuscript_manifest.json`. Each block in the JSON names
its source file; `meta.integrity` records the hash check and `meta.missing` the
nulls.

## Assets (all local, no CDN)

- `public/textures/earth_day_4096.jpg`: NASA Blue Marble (land and oceans), public domain, via Wikimedia Commons "Whole world - land and oceans 12000.jpg", resized.
- `public/textures/earth_night_4096.jpg`: NASA Earth at Night (Black Marble), public domain, via Wikimedia Commons "The earth at night.jpg", resized.
- `public/textures/earth_water_2048.png`: ocean mask derived from the day map (colour threshold), used for the sun glint.
- `public/data/celestrak_active.tle`: CelesTrak active-satellites TLE snapshot, see `tle_provenance.json` for date and count; `tle_sample_5000.tle` is the deterministic 5,000-object subset the page propagates.
- Fonts: Fraunces, Instrument Sans, IBM Plex Mono (SIL OFL), bundled from @fontsource.
- `.claude/skills/gsap-*`: GSAP's official agent skills (MIT), see `GSAP_SKILLS_SOURCE.txt`.

The two highlighted satellites are a scripted illustration, not real objects,
and the page says so.

## Architecture

- One frame loop: GSAP's ticker drives Lenis (`autoRaf: false`, added with
  priority), the simulation clock, and the R3F render (`frameloop="never"`,
  `advance()` per tick). `gsap.ticker.lagSmoothing(0)`.
- SGP4 runs in a Web Worker (`src/scene/satWorker.ts`) once per real second of
  simulated time; the GPU interpolates between two snapshots.
- Camera poses are authored in a sun frame (Sun along +x) and rotated into the
  inertial scene at load, so chapter 1 always faces the night side.
