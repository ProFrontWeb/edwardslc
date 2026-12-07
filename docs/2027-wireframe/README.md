# Edwards Landscape Group · 2027 wireframe

Open `index.html` locally, or run `python3 -m http.server 8000` in this directory and visit `http://localhost:8000`. Navigation also works after extracting the ZIP without starting a server. These are review pages, not replacement production routes.

## Cloudflare branch preview

The root of the `codex/2027-responsive-wireframe` Pages deployment serves this wireframe. Use the **Branch Preview URL** in the Cloudflare PR comment; a commit-specific preview URL stays pinned to its original build. Only this exact branch selects the wireframe routes. Production and other branches still build the existing Astro site.

To reproduce the branch build locally, run `CF_PAGES_BRANCH=codex/2027-responsive-wireframe npm run build` at the repository root and serve `dist/`.

## Editing

Edit shared templates and content in `build.py`, styles and interactions in `assets/`, then run `python3 build.py` to regenerate the 21 static pages. No dependencies are required for a normal rebuild. An optional path to the original reference HTML re-extracts its artwork and requires Pillow with WebP support.

Draft copy is marked `[Placeholder]`. Photo slots are intentionally empty. There are no stock photos, video downloads, trackers, external fonts, or form integrations. The homepage’s neutral still is a 337-byte SVG. The BBB badge links to the supplied business profile. The form checks inputs locally; it neither submits nor stores them. All pages request no indexing. Review content, photo permissions, availability, privacy language and any form integration before launch.

## Verification

- Rendered all 21 pages at 320, 375, 390, 768 and 1440 CSS pixels: 105 checks, no page overflow or clipped header quote buttons, fields, headings, figures or footer artwork. Visually inspected homepage renders on mobile and desktop.
- Tested the mobile menu’s Escape/focus behavior and the mobile form’s empty, invalid-email and completed states. Verified six required-field errors and focus on the first invalid field.
- Ran 16 structural axe-core rules against all 21 documents. No violations reported in that subset. Checked 651 internal links, assets and fragment references.
- Local performance budget: the homepage HTML, CSS, JS, neutral still, mark and award total 31,758 bytes before compression. Including both lazy-loaded footer images brings the total to 46,509 bytes. This is an asset measurement, not a measured load time.
- A throttled mobile Lighthouse run and real-device screen-reader testing are still needed on staging. No production Core Web Vitals score is claimed. To run Lighthouse locally with Chrome installed, serve the folder and run `npx lighthouse http://localhost:8000 --only-categories=performance,accessibility --view`.
