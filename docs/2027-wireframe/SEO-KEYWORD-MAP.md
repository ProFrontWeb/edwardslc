# Search intent and keyword-to-page map

## Scope

The routes below use the existing production no-trailing-slash convention (except `/`). This is a pre-launch, content-based review of the 32 non-indexable wireframe pages, not a measured ranking or Search Console cannibalization report. The targets below are suggested primary topics and intents, not verified search-volume estimates or phrases that must be repeated verbatim. Related pages can share natural vocabulary and geographic terms where useful.

The audit identified these main overlaps and separated their roles:
- Home is the broad local business landing page; Services is a service-discovery hub; Lawn Care owns commercial recurring-care planning and directs visitors to distinct mowing, turf treatment, aeration, seeding and cleanup pages; Landscaping focuses on planting and installation; Landscape Design focuses on planning. Hardscaping and landscape drainage retain their distinct construction and water-management intents.
- Mulch installation, garden bed upkeep, and seasonal yard cleanup are separate service intents.
- Our Work is a portfolio, with individual project case studies rather than competing contractor landing pages.
- Resources is an informational library; the four articles cover early spring startup, preparation for summer heat, early fall recovery, and late-fall readiness before winter dormancy. The late-fall article refers readers to the earlier recovery guide for seeding and renovation timing instead of repeating its plan.
- Service Areas is the geographic coverage hub; individual community pages focus on address-level availability and property planning. The homepage retains the broad provider intent and individual service pages own the detailed service-specific topics; quote/contact focuses on contacting the business.
- Each of the twelve service detail and hub pages retains Lynchburg as the primary market while explicitly covering surrounding Central Virginia. The individual service pages link to all six community pages, and the community pages link to the relevant service information. No service-by-community duplicates are generated.
- Related-service, project, and seasonal-guide links now lead readers to the page that owns each topic.

## Primary page intents

| URL | Suggested primary topic/query | Intent |
| --- | --- | --- |
| `/` | lawn care and landscaping company Lynchburg VA | Commercial / broad local business |
| `/services` | lawn and landscape service list | Commercial navigation / service discovery |
| `/services/lawn-care` | recurring lawn care services Lynchburg VA | Commercial / coordinated ongoing and seasonal lawn care |
| `/services/mowing` | weekly lawn mowing Lynchburg VA | Commercial / recurring mowing service |
| `/services/aeration-seeding` | core aeration and overseeding Lynchburg VA | Commercial / turf renovation |
| `/services/fertilization-weed-control` | lawn fertilization and weed control Lynchburg VA | Commercial / lawn treatment |
| `/services/mulching` | mulch installation Lynchburg VA | Commercial / mulch application |
| `/services/bed-maintenance` | garden bed maintenance Lynchburg VA | Commercial / established bed upkeep |
| `/services/tree-shrub-care` | tree and shrub care Lynchburg VA | Commercial / woody plant upkeep |
| `/services/fall-winter-cleanup` | fall and winter yard cleanup Lynchburg VA | Commercial / leaf and debris removal |
| `/services/landscaping` | landscape planting and installation Lynchburg VA | Commercial / planting and installation |
| `/services/landscape-design` | landscape design and planning Lynchburg VA | Commercial / planning and design |
| `/services/hardscaping` | hardscaping contractor Lynchburg VA | Commercial / hard surface construction |
| `/services/drainage` | landscape drainage contractor Lynchburg VA | Commercial / drainage solution |
| `/our-work` | landscape and hardscape project gallery | Portfolio / project examples |
| `/our-work/paver-patio` | paver patio retaining wall project photos | Portfolio / specific case study |
| `/our-work/terraced-retaining-walls` | terraced retaining wall planting project photos | Portfolio / specific case study |
| `/service-areas` | Edwards Landscape Group service areas | Local navigation / service availability |
| `/service-areas/lynchburg` | Edwards service availability in Lynchburg | Local coverage / property planning |
| `/service-areas/forest` | lawn and landscape services Forest VA | Local coverage / property planning |
| `/service-areas/bedford` | lawn care and landscape services Bedford VA | Local coverage / property planning |
| `/service-areas/amherst` | seasonal lawn and landscape care Amherst VA | Local coverage / property planning |
| `/service-areas/madison-heights` | landscape maintenance Madison Heights VA | Local coverage / property planning |
| `/service-areas/smith-mountain-lake` | lawn and landscape services Smith Mountain Lake | Local coverage / property planning |
| `/about` | Edwards Landscape Group company and reviews | Branded / company identity |
| `/resources` | seasonal lawn care guides Virginia | Informational navigation / guides |
| `/resources/spring-to-summer-lawn-care` | spring to summer lawn care heat preparation | Informational / transition into heat |
| `/resources/summer-to-fall-lawn-care` | early fall lawn recovery after summer heat | Informational / early-fall renovation |
| `/resources/winter-lawn-prep` | late fall lawn preparation before winter dormancy | Informational / post-renovation winter readiness |
| `/resources/winter-to-spring-lawn-care` | early spring lawn care checklist after winter | Informational / post-winter start |
| `/contact` | Edwards Landscape Group quote contact | Transactional / quote request |
| `/privacy` | Edwards Landscape Group privacy policy | Legal / policy (not a commercial keyword target) |

Privacy is an administrative page, not a commercial search target.

## Maintain the separation

- Keep titles, descriptions, main headings, descriptions in structured data, and internal anchor labels aligned with the page's actual content. Use Lynchburg, VA and Central Virginia or surrounding communities naturally on service pages; the area pages provide local context and address-level availability rather than separate copies of each service. The `SEO_METADATA` and `SERVICE_HEADINGS` mappings in `build.py` centralize the page-specific metadata and selected headings.
- Do not create location/service combinations or new pages targeting the same purpose without a distinct, useful offering or user need. Do not use a canonical tag to collapse legitimately different pages.
- After launch, inspect Google Search Console query/page pairs and compare impressions, ranking and click patterns for the same query and location. Investigate multiple ranking URLs only if the search intent is the same and performance suggests competition.

## Verification

The 32-page remediation revision adds one service hub and preserves the existing clean canonical routes. The route checker validates titles, descriptions, H1 headings, canonicals, schema nodes, coverage and internal references. All six service-area guides link to the shared service pages including the lawn-care hub. No service-by-location duplicates or production indexing/ranking changes were made.

References: [Google Search Central's title-link guidance](https://developers.google.com/search/docs/appearance/title-link), [SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide), and [Virginia Cooperative Extension fall lawn care guidance](https://www.pubs.ext.vt.edu/430/430-520/430-520.html) for the distinction between early fall turf establishment and late-fall preparation.
