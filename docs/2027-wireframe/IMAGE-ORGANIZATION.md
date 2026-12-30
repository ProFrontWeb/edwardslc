# Website image organization

All image files used by the 2027 wireframe are stored in `assets/images/`, independent of the original archive at `public/assets/Photos/`. The active wireframe no longer uses its former `assets/photos/` directory. The original archive was left unchanged.

## Folders

- `brand/` — shared logo, favicon and fallback artwork.
- `credentials/` — business accreditation and recognition graphics.
- `home/` and `about/` — unique page imagery.
- `services/overview/` and `services/<service>/` — distinct service and overview images.
- `service-areas/<community>/` — distinct representative job photographs; no unverified project location is claimed.
- `our-work/portfolio/` — unique portfolio imagery; `our-work/<project>/` — complete project photo sets, including the canonical files used for each project's linked preview cards.
- `resources/overview/` and `resources/<article>/` — unique resource cover and article photos.

## Image manifest

`image-manifest.json` records the photo slot, organized asset filename, alt text, actual pixel dimensions, original source blob hash, and website asset blob hash. The source identifiers are provenance only: they do not need to exist in the working tree to build the wireframe. The build uses only the organized image files. Update the manifest when adding or changing a photo and regenerate using `python3 build.py`.

The build rejects duplicate canonical editorial asset paths, content hashes and source hashes, missing files, changed file hashes, duplicate photos on a single page and missing or unused page photo assignments. The 101 distinct editorial photographs each have one canonical file. The sole exception to single-placement photography is a linked preview card on Our Work or Services showing a photo from its own project detail gallery. The manifest explicitly marks these four references with `project_preview`; the build verifies that each matches its canonical project photo and cannot be reused across unrelated pages. The paver patio has five original photos and the retaining-wall project has four original photos, with no repeated photo within either gallery. Logos, the favicon, and the BBB accreditation graphic are intentionally shared sitewide. Owner profiles in resource articles retain author text, link and structured-data identity without repeating the visible portrait.

New image derivatives and previously embedded metadata were stripped of EXIF during this pass. Image names are descriptions of the visible subjects, not client names or asserted addresses.

## Verification

- 31 generated pages; 101 distinct editorial photographs and 101 unique asset and source hashes, with 105 editorial placements including four explicitly linked project preview references.
- Earlier image organization pass: 1,334 internal file/fragment references and 31 JSON-LD graphs checked. No generated page references either legacy photo folder.
- Earlier image organization pass: 124 responsive layout checks at 320, 390, 768 and 1440 CSS pixels: no missing photos, horizontal overflow, or photo clipping.
- 35 existing Astro site templates/configuration/preview source files inspected for references to the photo archive; none found.
- No changes to the live production site or the original raw photo collection.
