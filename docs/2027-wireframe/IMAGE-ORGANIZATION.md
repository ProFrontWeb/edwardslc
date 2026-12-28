# Website image organization

All image files used by the 2027 wireframe are stored in `assets/images/`, independent of the original archive at `public/assets/Photos/`. The active wireframe no longer uses its former `assets/photos/` directory. The original archive was left unchanged.

## Folders

- `brand/` — shared logo, favicon and fallback artwork.
- `credentials/` — business accreditation and recognition graphics.
- `home/` and `about/` — unique page imagery.
- `services/overview/` and `services/<service>/` — distinct service and overview images.
- `service-areas/<community>/` — distinct representative job photographs; no unverified project location is claimed.
- `our-work/portfolio/` and `our-work/<project>/` — unique portfolio and project-detail angles.
- `resources/overview/` and `resources/<article>/` — unique resource cover and article photos.

## Image manifest

`image-manifest.json` records the photo slot, organized asset filename, alt text, actual pixel dimensions, original source blob hash, and website asset blob hash. The source identifiers are provenance only: they do not need to exist in the working tree to build the wireframe. The build uses only the organized image files. Update the manifest when adding or changing a photo and regenerate using `python3 build.py`.

The build rejects duplicate editorial asset paths, duplicate content hashes, duplicate source hashes, missing files, changed file hashes, and missing or unused page photo assignments. Each of the 101 editorial photo placements uses its own distinct image. A perceptual hash/crop-similarity review found no close duplicate photo pairs among the chosen images. Logos, the favicon, and the BBB accreditation graphic are intentionally shared sitewide. Owner profiles in resource articles retain author text, link and structured-data identity without repeating the visible portrait. Different verified views of each named project are distributed among the overview cards and project detail pages; duplicated gallery shots were removed.

New image derivatives and previously embedded metadata were stripped of EXIF during this pass. Image names are descriptions of the visible subjects, not client names or asserted addresses.

## Verification

- 31 generated pages; 101 editorial photographs, 101 unique asset and source hashes.
- 1,334 internal file/fragment references and 31 JSON-LD graphs checked. No generated page references either legacy photo folder.
- 124 responsive layout checks at 320, 390, 768 and 1440 CSS pixels: no missing photos, horizontal overflow, or photo clipping.
- 35 existing Astro site templates/configuration/preview source files inspected for references to the photo archive; none found.
- No changes to the live production site or the original raw photo collection.
