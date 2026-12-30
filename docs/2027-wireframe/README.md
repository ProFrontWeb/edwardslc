# Edwards Landscape Group · 2027 wireframe

Open `index.html` locally, or run `python3 -m http.server 8000` in this directory and visit `http://localhost:8000`. Navigation also works after extracting the ZIP without starting a server. These are review pages, not replacement production routes.

## Cloudflare branch preview

The root of the `codex/2027-responsive-wireframe` Pages deployment serves this wireframe. Use the **Branch Preview URL** in the Cloudflare PR comment; a commit-specific preview URL stays pinned to its original build. Only this exact branch selects the wireframe routes. Production and other branches still build the existing Astro site.

To reproduce the branch build locally, run `CF_PAGES_BRANCH=codex/2027-responsive-wireframe npm run build` at the repository root and serve `dist/`.

## Preview robots.txt

The branch preview serves its own plain-text `/robots.txt` from `scripts/wireframe-preview/public/robots.txt`. Crawling is allowed so crawlers can read the preview pages' `noindex,nofollow` directives; no production sitemap is advertised by the review host. This is intentionally separate from `public/robots.txt`, which remains the production configuration. Keep indexing disabled on review deployments and recheck production robots.txt and sitemap before launch.

## Navigation routes

The main navigation uses `services/`, `our-work/`, `service-areas/`, `about/`, and `resources/`. Project details are nested under `our-work/`; resource articles are nested under `resources/`. Six community coverage pages are nested under `service-areas/` and linked from its hub. The hub also explicitly lists Evington, Franklin County, Goode, Hardy, Huddleston, Moneta and Timberlake, with direct anchor links from sitewide coverage sections. The lawn care hub and eleven individual service pages retain Lynchburg and Central Virginia in their titles, headings and descriptions; each service page and the lawn care hub link to all 13 named service areas, using the six dedicated location guides and seven hub anchors. No service-by-community duplicates are included. Each uses address-confirmation language, distinct property-planning guidance and representative company photography rather than asserting a project location. The local review documents retain relative `index.html` links for offline review. The deployment adapter rewrites those links and all local asset references to root-relative URLs, preserving query strings and fragments. The hosted preview uses clean URLs without a trailing slash (except `/`).

## Canonical URLs

Each generated page has a canonical link and aligned structured-data URLs pointing to its intended `https://edwardscapes.com` production URL, using the existing no-trailing-slash convention (except `/`). The hosted preview exposes flat `.html` assets via Cloudflare Pages' extensionless routes. Local files remain offline-compatible, and every preview page retains `noindex,nofollow`.

## URL migration and launch safeguards

The preview public `_redirects` file contains exact, one-hop 301 redirects for the six renamed gallery/blog routes and their legacy `.html`, trailing-slash and directory-index aliases. Every canonical page also has redirects from its alternate URL forms. Current service slugs and `/about`, `/contact`, `/privacy`, `/services` and `/` are preserved; `/services/drainage` is a distinct new route. Unknown routes return the custom `404.html` rather than a soft-404 homepage. No catch-all redirects are used.

Run `node scripts/check-wireframe-routing.mjs` at the repository root to verify routing, canonical URLs, schema references and redirects against the source. When adding or renaming a page, run `node scripts/check-wireframe-routing.mjs --write` to regenerate the explicit redirect rules and review the legacy mapping. After a wireframe branch build, run `node scripts/check-wireframe-routing.mjs --dist` to verify the deployed output. Keep the preview sitemap unpublished. At launch, enable this same clean-route build and redirect configuration for the production redesign atomically, regenerate the production XML sitemap from the final canonical pages, remove review-only noindex directives on production only, and test the actual redirects (including host/protocol variants configured at Cloudflare) before submitting the sitemap to Search Console. The current production branch build is unchanged.

## Structured data

`build.py` generates one connected Schema.org JSON-LD graph per page using the same canonical URLs and content as the templates. It includes stable LocalBusiness and WebSite IDs, the founder's Person entity on About, page-specific Service and BlogPosting entities, collection item lists, breadcrumb trails, and real project/photo metadata. It uses the published city/region, telephone, business hours, social links and coverage areas; no street address, coordinates, author byline, pricing or rating is invented. The AI-generated drainage illustration is not included as structured photo data. Before launch, confirm any publicly appropriate business address and author details, align canonical routes, and use Google's Rich Results Test and the Schema Markup Validator. The wireframe remains `noindex,nofollow`; preview schema does not imply rich-result eligibility.

## Search intent

See [SEO-KEYWORD-MAP.md](SEO-KEYWORD-MAP.md) for the pre-launch content-overlap audit, the primary search intent of each of the 32 pages, and the internal-linking strategy. This is not a Search Console rankings audit. The metadata now lives in `SEO_METADATA` in `build.py`.

## Privacy and launch review

The complete redesign privacy notice is generated from `content/privacy-policy.html` and is linked from the quote form as well as the footer. The form's optional SMS checkbox distinguishes service-related text consent from the required phone field. The policy reflects the existing operational site's privacy contact details, Web3Forms quote submission, Google Ads conversion measurement and Cloudflare hosting; the preview itself has no form delivery or site-added advertising scripts.

Before publication, the business owner and legal reviewer should confirm:

- Current privacy contact email, mailing address, data categories, and any customer management, payment, messaging, hosting or other provider arrangements.
- Actual cookie and ad configurations, whether any activity qualifies as targeted advertising, sale or sharing under applicable privacy laws, and any required consent and opt-out controls. A policy alone does not implement those controls.
- Actual business and provider retention/deletion settings, security measures, rights-request authentication, appeal handling, jurisdictional obligations and applicable procedures.
- Optional SMS opt-in and opt-out handling (including STOP), messaging purpose, consent records, carrier requirements, and the policy's proposed restriction on sharing mobile opt-in or consent data for unrelated marketing.
- Actual launch/effective date and removal or replacement of the copy that explicitly describes the review preview once the operational site is deployed. Keep the policy aligned with the final working form, analytics and service providers.

Reference materials: [Virginia Consumer Data Protection Act scope](https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-576/), [Virginia consumer rights](https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-577/), [Virginia privacy notice requirements](https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-578/), [Google partner sites privacy information](https://policies.google.com/technologies/partner-sites), [Web3Forms Privacy Policy](https://web3forms.com/privacy), [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/) and [FCC consent revocation order](https://docs.fcc.gov/public/attachments/FCC-24-24A1.pdf). These are drafting references, not a legal compliance determination.

## Article founder profile and credits

Each resource article includes Will Edwards' founder profile, existing headshot and a direct link to his About biography. The profile uses the same Person identifier as the About page. Do not label him as an article author, reviewer or contributor unless that role is confirmed. The per-article `ARTICLE_CREDITS` mapping in `build.py` controls the corresponding visible credit and structured data; leaving a route unassigned shows only the founder profile.

## Quote form spam protection

The wireframe includes a hidden Web3Forms-style `botcheck` honeypot and an explicitly labeled, keyboard-accessible hCaptcha preview checkbox. Local validation rejects a checked honeypot and requires the preview checkbox. This is a layout and interaction demo, not real bot verification; no third-party scripts, CAPTCHA tokens, access keys or submissions are sent from the wireframe.

Before enabling email delivery on the redesigned site:

1. Port the corrected Web3Forms integration from `src/pages/contact.astro` (including field names, recipient access key, POST handling, consent and success/error handling). Keep the hidden `name="botcheck"` checkbox unchecked by default. Preserve the success-only Google Ads conversion logic: keep the base tag separate from the conversion event, require both an HTTP 2xx response and Web3Forms JSON `success: true`, guard duplicate in-flight submissions, and emit exactly one conversion after confirmed success. Never emit on page load, button click, local preview validation, CAPTCHA rejection or provider failure. Keep advertising tags and actual requests disabled in the review preview.
2. Replace the entire local CAPTCHA preview with `<div class="h-captcha" data-captcha="true"></div>` inside the form and load `<script src="https://web3forms.com/client/script.js" async defer></script>` once on the contact page. Consider the widget's compact size on narrow screens.
3. Confirm hCaptcha is enabled and mandatory in the Web3Forms dashboard's spam settings. Reject missing or expired CAPTCHA tokens in the real submit handler, include the valid token with the real submission, and handle Web3Forms verification errors. Remove the preview-only validation and copy rather than treating a checked preview box as verification.
4. Test a legitimate request, a missing/invalid CAPTCHA, a populated honeypot and the success/error states on staging before launch. Confirm the submission reaches the intended business inbox and that the final privacy notice covers the live CAPTCHA/form providers.

See [Web3Forms hCaptcha setup](https://docs.web3forms.com/getting-started/customizations/spam-protection/hcaptcha).

## Quote conversion regression check

Run `node --test scripts/check-quote-conversion.mjs` at the repository root. This checks the launch integration with mocked form responses and tracking calls, including failed requests, retries and duplicate submissions. The branch preview remains a non-submitting, analytics-free demo; at launch, repeat these checks with a staging form and test conversion destination before enabling production measurement.

## Editing

Edit shared templates and content in `build.py`, styles and interactions in `assets/`, then run `python3 build.py` to regenerate the static pages. No dependencies are required for a normal rebuild. An optional path to the original reference HTML re-extracts its artwork and requires Pillow with WebP support.

All deployed photos and branding artwork are in page-specific subfolders of `assets/images/`, independent of the original `public/assets/Photos/` archive. See [IMAGE-ORGANIZATION.md](IMAGE-ORGANIZATION.md) and [image-manifest.json](image-manifest.json) for the image workflow and source provenance. The earlier curated photo pass is preserved in [PHOTO-SELECTION.md](PHOTO-SELECTION.md) as historical documentation. Hours and social URLs come from the existing website. The BBB badge links to the supplied business profile. The form checks inputs locally; it neither submits nor stores them. All pages request no indexing. Draft text remains subject to review, including project descriptions, reviews, availability, privacy language and any form integration before launch.

## SEO content remediation

The review site now contains 32 canonical pages, including the distinct commercial `/services/lawn-care` hub. Home remains the broad local provider landing page; existing service URLs stay unchanged. Expanded mowing, landscaping, hardscaping, design and drainage pages and both project case studies retain their existing images. Forest and Bedford coverage guides have more specific property-planning advice without attributing unverified project locations. The lawn care hub uses the existing visual components and does not duplicate editorial photography.

The preview route checker covers the new hub, unique metadata and H1s, JSON-LD node IDs and relationships, business phone and hours, service coverage, canonical/redirect destinations and noindex preservation. Regenerate the source and redirects with `python3 docs/2027-wireframe/build.py` and `node scripts/check-wireframe-routing.mjs --write`. Production sitemap, indexing, form integration, PageSpeed work and launch validation remain separate owner-managed steps.

## Verification

Project gallery restoration: restored all five paver patio photos and four three-tier retaining-wall photos in their project detail pages. The four corresponding linked preview cards reuse the same canonical project image files, with no duplicate files or unrelated reuse. Portrait gallery images retain their original aspect ratios.

Image organization pass: regenerated all 31 pages with 101 distinct editorial photographs, each placed once in its own page/service image folder. Checked unique source and website image blob hashes, close visual similarity, actual dimensions, alt text, 1,334 internal file/fragment references and 31 JSON-LD graphs. All 124 browser layout checks (31 pages × four viewport widths) passed with no missing images, horizontal overflow, or clipped project photos. The original raw archive remains untouched; the superseded wireframe photo copies are removed. Shared branding and accreditation graphics remain intentionally reused.

Curated job-photo pass: visually reviewed 112 representative album photos and selected 23 optimized WebP derivatives (5.6 MB total, EXIF removed). Regenerated all 31 pages; exactly 18 generated pages changed, with 47 uses of the new photos. Verified 1,279 relative file and asset references, 31 JSON-LD graphs, all new image dimensions and nonempty photo alt text, and 72 targeted browser checks (18 pages at 320, 390, 768 and 1440 CSS pixels), with no missing images, horizontal overflow or clipped new images. The actual drainage job photo replaces the generated hero illustration. Existing service URLs and locations are unchanged.

Google Business Profile coverage alignment: all 11 named localities supplied by the business are included in the coverage sections and area-served structured data, while retaining the six existing guides and adding seven named hub anchors rather than thin location pages. The regional label remains Central Virginia, not a statewide service promise. Verified all internal anchor links and 21 coverage pages.

Hybrid service coverage: regenerated all 31 pages and verified 1,315 internal file and fragment references, unique page metadata, canonical URLs and JSON-LD. Validated headings, hero images and all six community links in the Services overview and eleven service pages at 320, 390, 768, 1024 and 1440 CSS pixels (60 targeted layout checks), with no horizontal overflow. All other generated pages are unchanged.

Service-area expansion: regenerated all 31 pages, checked unique metadata and canonical URLs, parsed 31 JSON-LD graphs and verified 1,243 internal file and fragment references. All pages remain within two clicks from home. Tested the hub and all six community pages at 320, 390, 768, 1024 and 1440 CSS pixels (35 browser layout checks), including headings, card containment, image loading and quote links; no horizontal overflow was found. The remaining checks below describe earlier review passes.

Search-intent audit: 25 unique titles, descriptions, main headings and primary topics; checked 908 internal references and 25 JSON-LD graphs. All pages remain accessible in at most two clicks from the home page; no orphan or single-inbound pages were found.

Structured-data audit: parsed all 25 JSON-LD scripts, checked unique IDs within each graph, verified canonical alignment, article dates, breadcrumb and collection URLs, and image references against the repository. The audit does not replace production rich-result testing.

Route migration: verified both desktop and mobile navigation on 25 generated pages (250 navigation links), along with 876 internal file and fragment references. The original visual and accessibility review below predates the route migration.

- Rendered all 21 pages at 320, 375, 390, 768 and 1440 CSS pixels: 105 checks, no page overflow or clipped header quote buttons, fields, headings, figures or footer artwork. Visually inspected homepage renders on mobile and desktop.
- Tested the mobile menu’s Escape/focus behavior and the mobile form’s empty, invalid-email and completed states. Verified six required-field errors and focus on the first invalid field.
- Ran 16 structural axe-core rules against all 21 documents. No violations reported in that subset. Checked 651 internal links, assets and fragment references.
- The homepage uses a compressed still image from the repository; no video is loaded.
- A throttled mobile Lighthouse run and real-device screen-reader testing are still needed on staging. No production Core Web Vitals score is claimed. To run Lighthouse locally with Chrome installed, serve the folder and run `npx lighthouse http://localhost:8000 --only-categories=performance,accessibility --view`.
