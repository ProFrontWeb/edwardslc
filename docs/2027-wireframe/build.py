"""Generate the offline-friendly review pages from shared templates. Not a production deploy."""
import base64, hashlib, io, json, os, re, sys
from pathlib import Path
from html import escape, unescape

ROOT = Path(__file__).resolve().parent
if not (ROOT/'assets/site.css').exists():
    ROOT = ROOT.parents[1] / 'outputs/edwards-2027'
ASSETS = ROOT / 'assets'
ASSETS.mkdir(parents=True, exist_ok=True)
IMAGE_MANIFEST = json.loads((ROOT/'image-manifest.json').read_text(encoding='utf-8'))
ART_PATHS = {
    'edwards-mark': 'assets/images/brand/edwards-mark.webp',
    'edwards-logo': 'assets/images/brand/edwards-logo.webp',
    'award-image': 'assets/images/credentials/lynchburg-living-best-of-2027.webp',
}
# The source-slot names are template identifiers only. The manifest owns the
# final, organized files; neither of the original photo folders is needed.
PHOTO_ASSIGNMENTS=IMAGE_MANIFEST['pages']
def validate_image_manifest():
    entries=[entry for page_entries in PHOTO_ASSIGNMENTS.values() for entry in page_entries]
    # The only editorial reuse allowed is a project card showing a photo
    # from its own linked case study. The complete galleries own the files.
    canonical_by_page={(page,entry['asset']):entry for page,page_entries in PHOTO_ASSIGNMENTS.items()
                       for entry in page_entries if not entry.get('project_preview')}
    canonical=[entry for entry in entries if not entry.get('project_preview')]
    for key in ('asset','asset_sha','source_sha'):
        values=[entry[key] for entry in canonical]
        if len(values)!=len(set(values)):
            raise ValueError(f'Duplicate editorial photo {key} in image-manifest.json')
    preview_slots={'patio-highres-1.jpg':'our-work/paver-patio',
                   'terraced-wall-project-1.jpg':'our-work/terraced-retaining-walls'}
    preview_assets=set()
    for page,page_entries in PHOTO_ASSIGNMENTS.items():
        if len({e['asset'] for e in page_entries})!=len(page_entries):
            raise ValueError(f'Duplicate photo on {page or "home"}')
        for entry in page_entries:
            target=entry.get('project_preview')
            if not target:
                continue
            match=canonical_by_page.get((target,entry['asset']))
            if (page not in ('our-work','services') or preview_slots.get(entry['slot'])!=target
                    or not match or entry['asset'] in preview_assets
                    or any(entry[key]!=match[key] for key in ('asset_sha','source_sha','width','height','alt','source','asset_bytes'))):
                raise ValueError(f'Invalid linked project preview: {page} / {entry["slot"]}')
            preview_assets.add(entry['asset'])
    for entry in entries:
        relative=entry['asset']
        if not relative.startswith('assets/images/') or '..' in Path(relative).parts:
            raise ValueError(f'Image must be inside assets/images: {relative}')
        file=ROOT/relative
        if not file.is_file():
            raise FileNotFoundError(f'Missing organized website photo: {relative}')
        data=file.read_bytes()
        sha=hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()
        if sha!=entry['asset_sha']:
            raise ValueError(f'Image asset hash differs from manifest: {relative}')
validate_image_manifest()
FOUNDER_PORTRAIT=next(entry for entry in PHOTO_ASSIGNMENTS['about'] if entry['slot']=='will-headshot.jpg')

if len(sys.argv)>1:
    from PIL import Image
    ref = Path(sys.argv[1]).expanduser().read_text()
    for key, size in [('edwards-mark',120), ('edwards-logo',400), ('award-image',200)]:
        encoded = re.search('--'+key+r':url\("data:image/[^;]+;base64,([^"]+)',ref)[1]
        im = Image.open(io.BytesIO(base64.b64decode(encoded)))
        im.thumbnail((size,size))
        target=ROOT/ART_PATHS[key]
        target.parent.mkdir(parents=True,exist_ok=True)
        im.save(target, 'WEBP', quality=88)

def art(key, alt, lazy=True):
    w,h={'edwards-mark':(119,120),'edwards-logo':(400,225),'award-image':(200,200)}[key]
    return f'<img class="{key}" src="@{ART_PATHS[key]}" width="{w}" height="{h}" alt="{alt}"'+(' loading="lazy"' if lazy else '')+'>'

def link(path, label, cls=''):
    return f'<a class="{cls}" href="@{path}">{label}</a>'
def draft(s): return s
def eye(s): return f'<p class="eye">{s}</p>'
def para(s): return '<p>'+s+'</p>'
def heading(s): return '<h2>'+s+'</h2>'
def sec(content,cls='',id=''): return f'<section class="section {cls}"'+(f' id="{id}"' if id else '')+'><div class="wrap">'+content+'</div></section>'
def grid(items,cls=''): return f'<div class="grid {cls}">'+''.join(items)+'</div>'
def card(k,title,body='',action='',media=''):
    action=re.sub(r'\s*→\s*</a>', '</a>', action)
    action=action.replace('</a>', ' <span aria-hidden="true">→</span></a>')
    return '<article class="card">'+media+eye(k)+'<h3>'+title+'</h3>'+para(body)+action+'</article>'
images={
 'Homepage still image':('home-landscape-banner','Green lawn, landscaped planting beds and an Edwards crew member outside a brick home'),
 'Service overview':('crew-pavers-full','Edwards crew working on a paver walkway'),
 'Our Work image':('our-work-banner','Aerial view of a neatly striped lawn bordered by woodland and planting beds'),
 'About crew image':('about-crew-banner','Edwards crew member installing a paver patio'),
 'Team photo':('team-group','Edwards Landscape Group team outdoors'),
 'Approved project photo':('landscaping','Aerial view of an excavator and drainage pipes beside a house'),
 'Featured project':('hardscaping','Gray paver patio beside deck stairs and a brick house'),
 'Resources header image':('mowing','Aerial view of striped, freshly mowed lawns in a residential neighborhood'),
 'Lawn Mowing image':('lawn-hero','Mowed lawn with curved stripes and mountain views'),
 'Aeration &amp; Seeding image':('aeration-seeding','Core aerator with soil-plug tines on a residential lawn'),
 'Fertilization &amp; Weed Control image':('fertilization-weed-control','Lawn care worker spraying grass with a handheld sprayer'),
 'Mulching image':('mulched-front-beds-aerial','Aerial view of dark mulched planting beds around a home’s front walkway'),
 'Bed Maintenance image':('bed-maintenance','Aerial view of curved, edged planting beds with neatly trimmed shrubs'),
 'Tree &amp; Shrub Care image':('shrub-hero','Trees and shrubs in a mulched landscape bed'),
 'Fall &amp; Winter Cleanup image':('fall-winter-cleanup','Landscaper using a leaf blower to clear fallen leaves from a lawn'),
 'Hardscaping image':('hardscape-banner-highres','Edwards crew member working with pavers'),
 'Landscaping image':('crew-landscaping','Edwards crew working in a garden bed'),
 'Landscape Design image':('landscape-design','Landscape design drawing showing stone driveway columns and construction details'),
 'Drainage image':('drainage-aerial-real','Aerial view of a residential drainage installation in progress beside a home'),
}
# Curated, anonymized WebP derivatives of Edwards job photos (source blobs in PHOTO-SELECTION.md).
CURATED_PHOTOS = {
  "about-crew-banner": [
    "about-crew-banner.webp",
    1440,
    910,
    "Edwards crew member installing a paver patio"
  ],
  "mowed-lawn-residential-aerial": [
    "edwards-mowed-lawn-residential-aerial.webp",
    1440,
    1080,
    "Aerial view of a neatly striped lawn surrounding a home"
  ],
  "striped-lawn-open-landscape": [
    "edwards-striped-lawn-open-landscape.webp",
    1440,
    1080,
    "Fresh mowing stripes across a wide lawn bordered by mature trees"
  ],
  "mowing-striped-wooded-lawn": [
    "freshly-mowed-striped-lawn-wooded-edge.webp",
    1050,
    700,
    "Freshly mowed lawn with defined alternating stripes beside a wooded edge"
  ],
  "mowing-crew-sunlit-lawn": [
    "edwards-mowing-crew-sunlit-lawn.webp",
    826,
    1100,
    "Crew member mowing a green lawn beside sunlit trees"
  ],
  "striped-lawn-sidewalk": [
    "edwards-striped-lawn-sidewalk.webp",
    826,
    1100,
    "Even mowing stripes beside a residential sidewalk"
  ],
  "mulched-front-beds-aerial": [
    "edwards-mulched-front-beds-aerial.webp",
    1440,
    1084,
    "Aerial view of dark mulched planting beds around a home's front walkway"
  ],
  "landscaped-front-garden": [
    "edwards-landscaped-front-garden.webp",
    1006,
    784,
    "Front garden with curved mulched beds and a green lawn"
  ],
  "mulched-border-walkway": [
    "edwards-mulched-border-walkway.webp",
    826,
    1100,
    "Mulched garden border beside a lawn and fence"
  ],
  "shaped-shrubs-driveway": [
    "edwards-shaped-shrubs-driveway.webp",
    826,
    1100,
    "Neatly shaped shrubs edging a driveway beneath a mature tree"
  ],
  "evergreen-shrubs-lawn": [
    "edwards-evergreen-shrubs-lawn.webp",
    826,
    1100,
    "Evergreen shrubs and flowering plants in a shaped landscape bed"
  ],
  "mulched-tree-bed": [
    "edwards-mulched-tree-bed.webp",
    826,
    1100,
    "A mature tree surrounded by a dark mulched bed in a lawn"
  ],
  "terraced-planted-patio": [
    "edwards-terraced-planted-patio.webp",
    998,
    550,
    "Terraced garden beds with colorful flowers beside a paved outdoor seating area"
  ],
  "brick-walkway-stone-beds": [
    "edwards-brick-walkway-stone-beds.webp",
    826,
    1100,
    "Brick walkway framed by decorative stone beds and plants"
  ],
  "paver-walkway-front-planting": [
    "edwards-paver-walkway-front-planting.webp",
    826,
    1100,
    "Curved paver walkway around a planted front garden"
  ],
  "paver-installation-detail": [
    "edwards-paver-installation-detail.webp",
    1100,
    622,
    "Pavers being laid along the edge of an unfinished patio"
  ],
  "paver-project-aerial-in-progress": [
    "edwards-paver-project-aerial-in-progress.webp",
    1100,
    826,
    "Overhead view of a square paved surface with construction materials nearby"
  ],
  "straw-covered-yard": [
    "edwards-straw-covered-yard.webp",
    826,
    1100,
    "Straw-covered ground beside a wooded residential yard"
  ],
  "fallen-leaves-side-lawn": [
    "edwards-fallen-leaves-side-lawn.webp",
    826,
    1100,
    "Fallen leaves on grass beside a brick home and shrubs"
  ],
  "dormant-season-front-lawn": [
    "edwards-dormant-season-front-lawn.webp",
    826,
    1100,
    "Dormant-season lawn and front planting beds beside a house"
  ],
  "curved-wall-patio-aerial": [
    "edwards-curved-wall-patio-aerial.webp",
    1440,
    1080,
    "Aerial view of a paved outdoor area, curved retaining wall and lawn beside a pool"
  ],
  "curved-gravel-base-wall": [
    "edwards-curved-gravel-base-wall.webp",
    826,
    1100,
    "Curved gravel base and a low wall under construction"
  ],
  "retaining-wall-construction": [
    "edwards-retaining-wall-construction.webp",
    826,
    1100,
    "Worker constructing a block retaining wall in an excavated area"
  ],
  "dormant-season-mulched-beds": [
    "edwards-dormant-season-mulched-beds.webp",
    1100,
    826,
    "Aerial view of mulched planting areas and bare trees in a dormant-season landscape"
  ],
  "drainage-aerial-real": [
    "drainage-aerial.jpg",
    1200,
    900,
    "Aerial view of a residential drainage installation in progress beside a home"
  ]
}
def photo(key,alt,eager=False):
    if key in CURATED_PHOTOS:
        filename,width,height,_ = CURATED_PHOTOS[key]
        loading=' fetchpriority="high"' if eager else ' loading="lazy"'
        return '<figure class="photo"><img src="@photo/'+filename+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+escape(alt,quote=True)+'"'+loading+'></figure>'
    if key=='home-landscape-banner':
        return '<figure class="photo"><img src="@photo/home-landscape-banner.webp" width="1280" height="720" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key in ('crew-planting','crew-landscaping','crew-pavers-full'):
        dimensions={'crew-planting':(800,1200),'crew-landscaping':(800,1200),'crew-pavers-full':(1440,805)}
        width,height=dimensions[key]
        position=' style="object-position:center 58%"' if key!='crew-pavers-full' else ''
        loading=' fetchpriority="high"' if eager else ' loading="lazy"'
        return '<figure class="photo"><img src="@photo/'+key+'.jpg" width="'+str(width)+'" height="'+str(height)+'" alt="'+escape(alt,quote=True)+'"'+position+loading+'></figure>'
    if key=='shrub-hero':
        return '<figure class="photo"><img src="@photo/shrub-hero-fixed.jpg" width="900" height="1200" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='lawn-hero':
        return '<figure class="photo"><img src="@photo/lawn-hero.jpg" width="1200" height="900" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='hardscape-patio':
        return '<figure class="photo"><img src="@photo/hardscape-patio.jpg" width="1360" height="1440" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='hardscape-banner-highres':
        return '<figure class="photo"><img src="@photo/hardscape-banner-highres.jpg" width="1600" height="1364" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='drainage-banner-generated':
        return '<figure class="photo"><img src="@photo/drainage-banner-generated.jpg" width="1600" height="900" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='team-group':
        return '<figure class="photo"><img src="@photo/edwards-team.jpg" width="1440" height="960" alt="'+escape(alt,quote=True)+'" loading="lazy"></figure>'
    return '<figure class="photo"><img src="@photo/'+key+'.webp" width="1200" height="800" alt="'+escape(alt,quote=True)+'"'+(' fetchpriority="high"' if eager else ' loading="lazy"')+'></figure>'
def plate(label):
    if label in images:
        key,alt=images[label]
        return photo(key,alt,label=='Homepage still image' or (label.endswith(' image') and label!='Resources header image'))
    return '<figure><div class="plate" aria-hidden="true"></div><figcaption>'+draft(label)+'</figcaption></figure>'
def action(path,label): return link(path,draft(label)+' <span aria-hidden="true">↗</span>','btn')
def tel(label='Call (434) 942-2455'):
    if label.startswith('Call '): label='<span class="call-short">Call Edwards</span><span class="call-full">'+label+'</span>'
    return f'<a class="call" href="tel:+14349422455">{label}</a>'
def actions(*xs): return '<div class="actions">'+''.join(xs)+'</div>'
def hero(k,title,body,media,buttons='',crumb=''):
    return '<section class="hero"><div class="hero-copy">'+crumb+eye(k)+'<h1>'+title+'</h1>'+para(body)+buttons+'</div>'+plate(media)+'</section>'
def quote(): return sec(eye('Request a quote')+heading(draft('Tell us about your property.'))+action('contact', 'Request a Quote'),'quote')
AREA_PAGES = {
  "lynchburg": {
    "name": "Lynchburg",
    "h1": "Lawn & landscape care in Lynchburg",
    "seo": "Lynchburg, VA Service Area",
    "description": "Explore lawn and bed maintenance, landscape planning and quote availability for properties in Lynchburg, Virginia.",
    "summary": "Routine lawn care, bed upkeep and landscape improvements.",
    "image": "mowed-lawn-residential-aerial",
    "image_alt": "Aerial view of a neatly striped lawn surrounding a home",
    "hero": "From a compact city yard to a larger property on the edge of town, a well-planned routine makes outdoor space easier to enjoy.",
    "planning_title": "Care that follows your property through the year",
    "planning_text": "Shady lawns, sunny slopes and busy walkways can call for different approaches even within the same yard. Tell us what is working and where maintenance is falling behind; we will discuss a practical scope for your Lynchburg property.",
    "priority_title": "Make an entrance worth coming home to",
    "priority_text": "A tidy lawn is only one part of the picture. Edging, shrubs, mulch and the transition from drive to front door all contribute to a property that feels cared for.",
    "priorities": [
      "Keep lawn edges and walkways neat with mowing and routine bed work.",
      "Plan aeration, seeding and feeding around turf conditions.",
      "Refresh planting areas or discuss a larger landscape improvement."
    ],
    "faqs": [
      [
        "What should I include when asking for a Lynchburg estimate?",
        "Send your address, the parts of the yard you want cared for and your priorities. We can discuss the work and availability."
      ],
      [
        "Can lawn and landscape work be discussed together?",
        "Yes. Tell us which turf, bed or project needs you want covered so we can consider them together."
      ]
    ],
    "cta_title": "Let’s map out your Lynchburg landscape",
    "cta_body": "Tell us which parts of your yard need attention and request an estimate."
  },
  "forest": {
    "name": "Forest",
    "h1": "Lawn & landscape services in Forest, VA",
    "seo": "Forest, VA Lawn & Landscape Care",
    "description": "Discuss lawn maintenance, tree and shrub care, shaded planting beds and landscape improvements for your Forest, Virginia property.",
    "summary": "Care for lawns, mature trees and planting beds.",
    "image": "landscaped-front-garden",
    "image_alt": "Front garden with curved mulched beds and a green lawn",
    "hero": "A welcoming yard begins with care that respects the trees, planting beds and open lawn already on your property.",
    "planning_title": "Work with the shade as well as the sun",
    "planning_text": "On a property with mature trees, lawn and planting areas may need different attention from one side of the house to the other. We can discuss mowing, seasonal turf work and bed maintenance as a coordinated plan rather than a collection of disconnected jobs.",
    "priority_title": "A quieter approach to outdoor upkeep",
    "priority_text": "Whether your priority is a neat front yard or a more inviting space behind the house, start with the places you use and see most often. We can help identify a scope that fits.",
    "priorities": [
      "Review lawn conditions under tree cover and in open areas.",
      "Keep mulch and bed edges looking intentional.",
      "Consider shrub care and landscape updates alongside routine mowing."
    ],
    "faqs": [
      [
        "How can I arrange an estimate in Forest?",
        "Describe your property, its access and the work you have in mind when you contact us. We will confirm availability and discuss the scope."
      ],
      [
        "Can you consider shaded and sunny areas separately?",
        "Let us know where conditions differ across your yard; the service plan can take those areas into account."
      ]
    ],
    "cta_title": "Start a Forest yard care conversation",
    "cta_body": "Share your priorities and address so we can discuss the right scope for your property."
  },
  "bedford": {
    "name": "Bedford",
    "h1": "Bedford lawn care & outdoor improvements",
    "seo": "Bedford, VA Lawn & Landscape Care",
    "description": "Explore mowing, turf care, planting and outdoor improvements for Bedford properties, including access and site conditions when requesting a quote.",
    "summary": "Lawn maintenance, planting and outdoor projects.",
    "image": "curved-wall-patio-aerial",
    "image_alt": "Aerial view of a paved outdoor area, curved retaining wall and lawn beside a pool",
    "hero": "For Bedford properties, connect routine lawn care with the bigger picture: healthy turf, usable outdoor areas and landscape details that fit the site.",
    "planning_title": "Start with the ground beneath the view",
    "planning_text": "Open turf, changes in grade and the edges around a home each affect how a property is maintained. A conversation about access, drainage and your priorities helps determine which services are appropriate and when to schedule them.",
    "priority_title": "From regular visits to a fresh project",
    "priority_text": "Some properties need a steady mowing rhythm; others are ready for new plantings or a patio plan. Share the size and condition of the space so we can discuss the right next step.",
    "priorities": [
      "Discuss mowing needs for the full lawn, including slopes and access.",
      "Pair aeration and seeding with a realistic aftercare plan.",
      "Bring planting beds and hardscape edges into the maintenance conversation."
    ],
    "faqs": [
      [
        "What information helps with a Bedford quote?",
        "Share your address, property size, access considerations and the jobs you are considering. We will discuss the work with you."
      ],
      [
        "Can a project be planned alongside maintenance?",
        "Ask us about both recurring care and landscape improvements when you request your estimate."
      ]
    ],
    "cta_title": "Ready to improve your Bedford property?",
    "cta_body": "Describe the landscape and your goals; we will confirm availability and discuss a quote."
  },
  "amherst": {
    "name": "Amherst",
    "h1": "Seasonal lawn & landscape care in Amherst",
    "seo": "Amherst, VA Lawn & Landscape Care",
    "description": "Plan seasonal lawn care, turf recovery, bed maintenance and cleanup for your Amherst property. Confirm scheduling and service availability with Edwards.",
    "summary": "Seasonal turf care, leaf cleanup and garden upkeep.",
    "image": "fall-winter-cleanup",
    "image_alt": "Landscaper using a leaf blower to clear fallen leaves from a lawn",
    "hero": "Landscapes change with the seasons. A plan for mowing, turf recovery and planting areas helps you stay ahead of the work.",
    "planning_title": "Match the work to the season",
    "planning_text": "Begin with an honest look at your property: where grass is thinning, where leaves collect, and which beds need attention. From there, Edwards Landscape Group can discuss services and timing that suit your Amherst yard.",
    "priority_title": "A landscape you can plan around",
    "priority_text": "Tell us whether you are looking for recurring visits, seasonal cleanup or a longer-term design. We will review the scope and confirm availability for your address.",
    "priorities": [
      "Spring and summer: establish a mowing and bed-care rhythm.",
      "Late summer and fall: discuss turf repair and overseeding timing.",
      "Cooler months: plan cleanup and next season's improvements."
    ],
    "faqs": [
      [
        "How do I discuss seasonal care in Amherst?",
        "Contact us with your address and the tasks you would like help with. We will review timing and confirm availability."
      ],
      [
        "When should I ask about fall turf work?",
        "Reach out before the fall season so there is time to discuss lawn conditions, scheduling and seed aftercare."
      ]
    ],
    "cta_title": "Build your Amherst maintenance plan",
    "cta_body": "Contact us about timing, service availability and the work you have in mind."
  },
  "madison-heights": {
    "name": "Madison Heights",
    "h1": "Lawn & landscape maintenance in Madison Heights",
    "seo": "Madison Heights Landscape Care",
    "description": "Discuss recurring mowing, mulch and bed maintenance, and landscape improvements for properties in Madison Heights, Virginia.",
    "summary": "Recurring mowing, landscape bed care and property improvements.",
    "image": "mulched-front-beds-aerial",
    "image_alt": "Aerial view of dark mulched planting beds around a home's front walkway",
    "hero": "Keep everyday lawn maintenance manageable and make space for the outdoor projects that matter to you.",
    "planning_title": "What would make your yard easier to enjoy?",
    "planning_text": "Maybe it is a consistent cut, cleaner bed edges or a plan for thin grass. Share the areas that need work and any access concerns, and we can help define the right service visit for your Madison Heights property.",
    "priority_title": "Small details, noticeable difference",
    "priority_text": "A clean border around a walkway or a refreshed bed can change how the whole entrance feels. Combine those details with a realistic maintenance schedule for an easier-to-manage property.",
    "priorities": [
      "For the lawn: mowing, aeration, seeding and weed-control options.",
      "For the beds: mulching, maintenance and tree or shrub care.",
      "For the bigger picture: landscaping, design and hardscaping."
    ],
    "faqs": [
      [
        "What is the first step for Madison Heights service?",
        "Send us your address and a short description of the lawn or landscape work you need. We can then discuss an estimate."
      ],
      [
        "Can I request attention to beds as well as grass?",
        "Yes. Mention both when you reach out so the requested scope reflects the whole property."
      ]
    ],
    "cta_title": "Give us the details of your Madison Heights yard",
    "cta_body": "Tell us what you would like done and we will discuss the available options."
  },
  "smith-mountain-lake": {
    "name": "Smith Mountain Lake",
    "h1": "Landscape care around Smith Mountain Lake",
    "seo": "Smith Mountain Lake Landscape Care",
    "description": "Discuss lawn maintenance, planting, hardscaping and drainage priorities for a Smith Mountain Lake property. Confirm availability for your address.",
    "summary": "Property care and outdoor planning for lake-area sites.",
    "image": "terraced-planted-patio",
    "image_alt": "Terraced garden beds with colorful flowers beside a paved outdoor seating area",
    "hero": "A lake-area property deserves a plan that considers how you use the space, the shape of the site and the care it needs between visits.",
    "planning_title": "A property-first approach near Smith Mountain Lake",
    "planning_text": "Lake-area lots can vary in slope, access and distance from the water. Tell us about your site and goals before work begins. Where shoreline or drainage questions arise, check the applicable local requirements and discuss the right approach for your property.",
    "priority_title": "Enjoy the view; make a plan for the yard",
    "priority_text": "Whether you are improving a gathering space or arranging routine upkeep, let us know how often the property is used and what you would like addressed. Availability and scope can be confirmed with a quote.",
    "priorities": [
      "Set mowing and maintenance priorities for accessible lawn areas.",
      "Discuss plantings, mulch and outdoor features suited to the site.",
      "Coordinate any turf treatment with property conditions and product directions."
    ],
    "faqs": [
      [
        "Do you serve my part of Smith Mountain Lake?",
        "Send your property address and a description of the work. We will confirm whether the location and requested services are available."
      ],
      [
        "What should I mention about a lake-area property?",
        "Tell us about access, slopes, drainage and proximity to the water, along with any applicable site requirements."
      ]
    ],
    "cta_title": "Discuss your lake-area landscape",
    "cta_body": "Send your address and site priorities so we can review the proposed work and confirm availability."
  }
}
# Keep established location guides, and explicitly cover the remaining
# communities without generating thin or duplicate location landing pages.
ADDITIONAL_AREAS={
    'evington':'Evington',
    'franklin-county':'Franklin County',
    'goode':'Goode',
    'hardy':'Hardy',
    'huddleston':'Huddleston',
    'moneta':'Moneta',
    'timberlake':'Timberlake',
}
COVERAGE_LINKS={
    **{slug:(location['name'],'service-areas/'+slug) for slug,location in AREA_PAGES.items()},
    **{slug:(name,'service-areas#coverage-'+slug) for slug,name in ADDITIONAL_AREAS.items()},
}
areas=[name for name,_ in COVERAGE_LINKS.values()]
def coverage_links(current=None):
    return '<ul class="pills area-other-links">'+''.join(
        '<li>'+link(url,escape(name))+'</li>'
        for slug,(name,url) in COVERAGE_LINKS.items() if slug!=current)+'</ul>'

def area(dedicated=False):
    title='<h1>Service areas in Central Virginia</h1>' if dedicated else heading('Where we work in Central Virginia')
    more='' if dedicated else link('service-areas','See all service areas →')
    return sec(eye('Service areas')+title+para('Confirm service availability at your address.')+coverage_links()+more,'','service-areas')

def service_intro(intro):
    return intro+' Serving Lynchburg, VA and surrounding Central Virginia communities.'

def service_coverage():
    return sec(heading('Serving Lynchburg &amp; Central Virginia')+para('Explore your local community and confirm service availability for your address.')+coverage_links()+link('service-areas','See all service areas →'),'','service-areas')
nav=[('services','Services'),('our-work','Our Work'),('service-areas','Service Areas'),('about','About'),('resources','Resources')]
def navlinks(items,current):
    return ''.join(link(k,s).replace(' href=', ' aria-current="page" href=') if k==current else link(k,s) for k,s in items)
def header(current):
    brand=link('',art('edwards-mark','',False)+'<span>EDWARDS<small>LANDSCAPE GROUP</small></span>','brand')
    links=navlinks(nav,current)
    return '<a class="skip" href="#main">Skip to content</a><header><div class="head wrap">'+brand+'<nav class="wide" aria-label="Main navigation">'+links+'</nav><details class="menu"><summary>Menu</summary><nav aria-label="Mobile navigation">'+links+'</nav></details><div class="head-actions">'+tel() +action('contact','Request a Quote')+'</div></div></header>'
BUSINESS_DAYS=('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')
BUSINESS_OPENS='06:00:00'
BUSINESS_CLOSES='19:00:00'
def display_business_time(value):
    hour,minute,_=map(int,value.split(':'))
    return f'{hour%12 or 12}:{minute:02d} '+('AM' if hour<12 else 'PM')
BUSINESS_HOURS_LABEL='Daily, '+display_business_time(BUSINESS_OPENS)+'–'+display_business_time(BUSINESS_CLOSES)

def footer(current):
    instagram='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
    facebook='<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1v-2c0-.9.3-1.5 1.6-1.5h1.7V3.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.5-4 4.2v2.2H7.7V13h2.7v8h3.1z"/></svg>'
    return '<footer><div class="wrap foot"><div>'+art('edwards-logo','Edwards Landscape Group, Inc.')+para(draft('Lawn and landscape care for Central Virginia.'))+para('Lynchburg, Virginia<br>'+tel('(434) 942-2455')+'<br><a href="mailto:Will@edwardscapes.com">Will@edwardscapes.com</a>')+'<div class="social"><a href="https://www.instagram.com/edwardslandscapegroup/" aria-label="Instagram">'+instagram+'</a><a href="https://www.facebook.com/profile.php?id=61571902403468" aria-label="Facebook">'+facebook+'</a></div></div><div>'+eye('Explore')+'<nav aria-label="Footer">'+navlinks([nav[0],nav[1],nav[3],nav[4],('contact','Contact'),('privacy','Privacy policy')],current)+'</nav>'+eye('Accreditation')+'<a class="seal" href="https://www.bbb.org/us/va/lynchburg/profile/lawn-care/edwards-landscape-group-inc-0613-90039688/#sealclick"><img src="@assets/images/credentials/bbb-accreditation.png" width="200" height="65" loading="lazy" alt="Edwards Landscape Group BBB business profile"></a>'+para('Hours: '+BUSINESS_HOURS_LABEL)+para('Licensed • Insured • Locally-owned')+'</div></div><div class="wrap"><p class="footer-credit">Website by ProFront Web Design</p></div></footer>'
SITE_URL = 'https://edwardscapes.com/'
BUSINESS_ID = SITE_URL+'#business'
WEBSITE_ID = SITE_URL+'#website'

def canonical_url(path):
    return SITE_URL+(path.strip('/')+'/' if path.strip('/') else '')

def plain(value):
    return unescape(re.sub(r'<[^>]+>', '', value)).strip()

def ref_node(identifier):
    return {'@id':identifier}

# Credit an article only after the author's, reviewer's, or contributor's role is confirmed.
ARTICLE_CREDITS = {}
ARTICLE_CREDIT_LABELS = {'author':'Written by','reviewer':'Reviewed by','contributor':'With insights from'}

def article_byline(path):
    credit=ARTICLE_CREDIT_LABELS.get(ARTICLE_CREDITS.get(path))
    return ' · '+link('about#william-edwards',credit+' Will Edwards') if credit else ''

def founder_profile(path):
    credit=ARTICLE_CREDIT_LABELS.get(ARTICLE_CREDITS.get(path),'About the founder')
    return '<aside class="founder-profile" aria-labelledby="founder-profile-title"><div>'+eye(credit)+'<h2 id="founder-profile-title">Will Edwards</h2><p class="founder-role">Founder &amp; Owner, Edwards Landscape Group</p>'+para("Will is a Lynchburg business owner who has grown Edwards Landscape Group into a local team providing lawn care, landscape maintenance, planting and hardscaping in Central Virginia.")+link('about#william-edwards','Learn more about Will →')+'</div></aside>'

RLD_DEQ_URL = 'https://www.deq.virginia.gov/news-info/shortcuts/training-certification/responsible-land-disturber'
def rld_details():
    return para('Will Edwards holds a Responsible Land Disturber (RLD) certification issued by the Virginia Department of Environmental Quality.')+para('<a href="'+RLD_DEQ_URL+'">Virginia DEQ certification information ↗</a>')

def rld_credential():
    return {'@type':'EducationalOccupationalCredential','name':'Responsible Land Disturber (RLD)',
            'credentialCategory':'Professional certification',
            'recognizedBy':{'@type':'Organization','name':'Virginia Department of Environmental Quality','url':RLD_DEQ_URL}}

def info_card(title,body):
    return '<article class="card"><h3>'+title+'</h3>'+body+'</article>'

def founder_image_node():
    portrait_url=SITE_URL+FOUNDER_PORTRAIT['asset']
    return {'@type':'ImageObject','@id':portrait_url+'#image','url':portrait_url,'contentUrl':portrait_url,
            'caption':FOUNDER_PORTRAIT['alt'],
            'width':{'@type':'QuantitativeValue','value':FOUNDER_PORTRAIT['width'],'unitText':'px'},
            'height':{'@type':'QuantitativeValue','value':FOUNDER_PORTRAIT['height'],'unitText':'px'}}

def structured_data(path, title, body):
    """Create one connected JSON-LD graph from the same content as the rendered page."""
    url=canonical_url(path)
    page_id=url+'#webpage'
    labels=dict(nav+[('contact','Contact'),('privacy','Privacy policy')])
    parent,_,slug=path.partition('/')
    match=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S)
    name=plain(match[1]) if match else plain(title)
    business={
        '@type':'LocalBusiness','@id':BUSINESS_ID,
        'name':'Edwards Landscape Group','url':SITE_URL,
        'telephone':'+14349422455','email':'Will@edwardscapes.com',
        'logo':SITE_URL+'assets/images/brand/edwards-logo.webp',
        'address':{'@type':'PostalAddress','addressLocality':'Lynchburg','addressRegion':'VA','addressCountry':'US'},
        'openingHoursSpecification':{'@type':'OpeningHoursSpecification',
            'dayOfWeek':['https://schema.org/'+day for day in BUSINESS_DAYS],
            'opens':BUSINESS_OPENS,'closes':BUSINESS_CLOSES},
        'sameAs':['https://www.instagram.com/edwardslandscapegroup/',
                  'https://www.facebook.com/profile.php?id=61571902403468',
                  'https://www.bbb.org/us/va/lynchburg/profile/lawn-care/edwards-landscape-group-inc-0613-90039688/'],
        'areaServed':[
            {'@type':'Place','name':'Central Virginia'},
            *[{'@type':'AdministrativeArea' if area=='Franklin County' else 'Place','name':area+', Virginia'} for area in areas]
        ] if 'id="service-areas"' in body or parent=='service-areas' else [{'@type':'Place','name':'Central Virginia'}],
    }
    site={'@type':'WebSite','@id':WEBSITE_ID,'url':SITE_URL,
          'name':'Edwards Landscape Group','publisher':ref_node(BUSINESS_ID),'inLanguage':'en-US'}
    page_type={'about':'AboutPage','contact':'ContactPage','services':'CollectionPage',
               'our-work':'CollectionPage','resources':'CollectionPage','service-areas':'CollectionPage'}.get(path,'WebPage')
    if parent=='our-work' and slug:
        page_type='ImageGallery'
    webpage={'@type':page_type,'@id':page_id,'url':url,'name':name,'inLanguage':'en-US',
             'isPartOf':ref_node(WEBSITE_ID),'publisher':ref_node(BUSINESS_ID),'about':ref_node(BUSINESS_ID)}
    graph=[business,site,webpage]
    # Use real photos included in this page, not placeholder or AI-generated illustrations.
    image_nodes=[]
    seen=set()
    for tag in re.findall(r'<img\b[^>]*>',body):
        attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',tag))
        src=attrs.get('src','')
        caption=plain(attrs.get('alt',''))
        if not src.startswith('@assets/images/') or src.startswith(('@assets/images/brand/','@assets/images/credentials/')) or 'ai-generated' in caption.lower() or src in seen:
            continue
        seen.add(src)
        image_url=SITE_URL+src[1:]
        img={'@type':'ImageObject','@id':image_url+'#image','url':image_url,'contentUrl':image_url,'caption':caption}
        for key in ('width','height'):
            if attrs.get(key,'').isdigit():
                img[key]={'@type':'QuantitativeValue','value':int(attrs[key]),'unitText':'px'}
        image_nodes.append(img)
        if page_type!='ImageGallery':
            break
    if image_nodes:
        graph.extend(image_nodes)
        primary=ref_node(image_nodes[0]['@id'])
        webpage['primaryImageOfPage']=primary
        webpage['image']=primary if page_type!='ImageGallery' else [ref_node(img['@id']) for img in image_nodes]
    if path=='about':
        owner_id=url+'#william-edwards'
        owner={'@type':'Person','@id':owner_id,'url':owner_id,'name':'William Edwards',
               'alternateName':'Will Edwards','jobTitle':'Founder and owner','worksFor':ref_node(BUSINESS_ID)}
        portrait=founder_image_node()
        portrait_id=portrait['@id']
        if not any(img['@id']==portrait_id for img in image_nodes):
            graph.append(portrait)
        owner['image']=ref_node(portrait_id)
        graph.append(owner)
        business['founder']=ref_node(owner_id)
        webpage['about']=[ref_node(BUSINESS_ID),ref_node(owner_id)]
    if path=='services':
        owner_id=canonical_url('about')+'#william-edwards'
        graph.append({'@type':'Person','@id':owner_id,'url':owner_id,'name':'William Edwards',
                      'alternateName':'Will Edwards','jobTitle':'Founder and owner',
                      'worksFor':ref_node(BUSINESS_ID),'hasCredential':rld_credential()})
        business['founder']=ref_node(owner_id)
        webpage['mentions']=ref_node(owner_id)
    if not path or path in ('about','contact','service-areas'):
        webpage['mainEntity']=ref_node(BUSINESS_ID)
    if path in ('services','our-work','resources','service-areas'):
        entries=(
            [('services/'+s[0],s[1]) for s in services] if path=='services' else
            [(p[0],p[1]) for p in projects] if path=='our-work' else
            [('service-areas/'+key,area['name']) for key,area in AREA_PAGES.items()] if path=='service-areas' else
            [(a[0],a[1]) for a in articles]
        )
        list_id=url+'#items'
        graph.append({'@type':'ItemList','@id':list_id,'name':labels[path],
                      'itemListElement':[{'@type':'ListItem','position':i,
                        'item':{'@type':'WebPage','@id':canonical_url(item_path)+'#webpage',
                                'url':canonical_url(item_path),'name':plain(item_name)}}
                         for i,(item_path,item_name) in enumerate(entries,1)]})
        webpage['mainEntity']=ref_node(list_id)
    crumb_name=labels.get(path,name)
    if parent=='services' and slug:
        service=next(s for s in services if s[0]==slug)
        crumb_name=plain(service[1])
        service_id=url+'#service'
        node={'@type':'Service','@id':service_id,'url':url,'name':crumb_name,'serviceType':crumb_name,
              'description':plain(service_intro(service[2])),'provider':ref_node(BUSINESS_ID),
              'areaServed':business['areaServed'],'mainEntityOfPage':ref_node(page_id)}
        if image_nodes:
            node['image']=primary
        graph.append(node)
        webpage['mainEntity']=ref_node(service_id)
        webpage['description']=node['description']
    elif parent=='service-areas' and slug:
        area=AREA_PAGES[slug]
        crumb_name=area['name']
        place_id=url+'#area'
        graph.append({'@type':'Place','@id':place_id,'name':area['name']+', Virginia'})
        webpage['about']=[ref_node(BUSINESS_ID),ref_node(place_id)]
        webpage['spatialCoverage']=ref_node(place_id)
        webpage['mainEntity']=ref_node(BUSINESS_ID)
        webpage['description']=area['description']
    elif parent=='resources' and slug:
        article=next(a for a in articles if a[0]==path)
        article_id=url+'#article'
        node={'@type':'BlogPosting','@id':article_id,'url':url,'headline':plain(article[1]),
              'datePublished':article[2],'articleSection':article[3],'publisher':ref_node(BUSINESS_ID),
              'mainEntityOfPage':ref_node(page_id),'inLanguage':'en-US'}
        if image_nodes:
            node['image']=primary
        owner_id=canonical_url('about')+'#william-edwards'
        portrait=founder_image_node()
        portrait_id=portrait['@id']
        graph.append(portrait)
        graph.append({'@type':'Person','@id':owner_id,'url':owner_id,'name':'William Edwards',
                      'alternateName':'Will Edwards','jobTitle':'Founder and owner',
                      'worksFor':ref_node(BUSINESS_ID),'image':ref_node(portrait_id)})
        webpage['mentions']=ref_node(owner_id)
        credit=ARTICLE_CREDITS.get(path)
        if credit=='author':
            node['author']=ref_node(owner_id)
        elif credit=='reviewer':
            webpage['reviewedBy']=ref_node(owner_id)
        elif credit=='contributor':
            node['contributor']=ref_node(owner_id)
        graph.append(node)
        webpage['mainEntity']=ref_node(article_id)
    elif parent=='our-work' and slug:
        project=next(p for p in projects if p[0]==path)
        webpage['description']=plain(project[2])
        webpage['about']=ref_node(canonical_url('services/hardscaping')+'#service')
        if image_nodes:
            webpage['associatedMedia']=[ref_node(img['@id']) for img in image_nodes]
    if path:
        trail=[('Home','')]
        if slug:
            trail.append((labels[parent],parent))
        trail.append((crumb_name,path))
        breadcrumb_id=url+'#breadcrumb'
        graph.append({'@type':'BreadcrumbList','@id':breadcrumb_id,
                      'itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':canonical_url(route)}
                                         for i,(label,route) in enumerate(trail,1)]})
        webpage['breadcrumb']=ref_node(breadcrumb_id)
    return '<script type="application/ld+json">'+json.dumps(
        {'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')
    ).replace('<','\\u003c')+'</script>'

# One page owns each search intent; metadata is explicit rather than inferred from similar service headings.
SEO_METADATA = {
  "": [
    "Lynchburg Lawn Care & Landscaping",
    "Find lawn care, landscape maintenance, planting, design, hardscaping and drainage services from Edwards Landscape Group in Central Virginia."
  ],
  "services": [
    "Our Lawn & Landscape Services",
    "Explore lawn care, landscape maintenance, design, hardscaping and drainage in Lynchburg, VA and surrounding Central Virginia communities."
  ],
  "services/mowing": [
    "Lawn Mowing in Lynchburg & Central VA",
    "Plan regular mowing in Lynchburg, VA and surrounding Central Virginia. Discuss cutting height, edging, property access and seasonal scheduling."
  ],
  "services/aeration-seeding": [
    "Aeration & Overseeding in Lynchburg & Central VA",
    "Plan core aeration and overseeding in Lynchburg, VA and Central Virginia. Discuss thin turf, compacted soil, seed selection and aftercare."
  ],
  "services/fertilization-weed-control": [
    "Fertilization & Weed Control in Lynchburg & Central VA",
    "Discuss lawn fertilization, weed control, soil conditions and treatment timing for properties in Lynchburg, VA and surrounding Central Virginia."
  ],
  "services/mulching": [
    "Mulch Installation in Lynchburg & Central VA",
    "Refresh garden and landscape beds across Lynchburg, VA and Central Virginia. Discuss mulch materials, depth and edge preparation with Edwards."
  ],
  "services/bed-maintenance": [
    "Garden Bed Maintenance in Lynchburg & Central VA",
    "Discuss weeding, bed edging, plant care and routine upkeep for established garden beds in Lynchburg, VA and surrounding Central Virginia."
  ],
  "services/tree-shrub-care": [
    "Tree & Shrub Care in Lynchburg & Central VA",
    "Discuss pruning priorities, plant-specific care and the condition of trees and shrubs in Lynchburg, VA and surrounding Central Virginia."
  ],
  "services/fall-winter-cleanup": [
    "Fall & Winter Yard Cleanup in Lynchburg & Central VA",
    "Request seasonal yard cleanup in Lynchburg, VA and Central Virginia. Discuss leaf collection, debris removal and priority landscape areas."
  ],
  "services/landscaping": [
    "Landscape Installation in Lynchburg & Central VA",
    "Plan new plantings and landscape bed installation in Lynchburg, VA and Central Virginia around sunlight, existing plants, access and site conditions."
  ],
  "services/landscape-design": [
    "Landscape Design in Lynchburg & Central VA",
    "Discuss landscape design, planting, circulation, materials and outdoor living priorities for properties in Lynchburg, VA and Central Virginia."
  ],
  "services/hardscaping": [
    "Hardscaping in Lynchburg & Central VA",
    "Plan patios, walkways and retaining walls in Lynchburg, VA and surrounding Central Virginia, including materials, slopes, drainage and site access."
  ],
  "services/drainage": [
    "Landscape Drainage in Lynchburg & Central VA",
    "Discuss standing water and landscape runoff in Lynchburg, VA and Central Virginia with Edwards, an NDS Professional Drainage Contractor."
  ],
  "our-work": [
    "Landscape Project Gallery",
    "Browse real Edwards Landscape Group lawn care, planting, paver patio and retaining wall project photos, including completed work and work in progress."
  ],
  "our-work/paver-patio": [
    "Paver Patio Transformation",
    "See how Edwards replaced gravel in front of an existing retaining wall with pavers to create a stable patio for family gatherings and warm evenings."
  ],
  "our-work/terraced-retaining-walls": [
    "Three-Tier Retaining Wall & Landscape Beds",
    "See how Edwards corrected backyard washout with three tiered landscape beds using Dominion Block Cornerstone 100 retaining wall blocks in Aspen."
  ],
  "service-areas": [
    "Service Areas in Central Virginia",
    "Browse the communities Edwards Landscape Group serves in Central Virginia, explore lawn and landscape services, and confirm availability for your address."
  ],
  "about": [
    "About Our Team & Reviews",
    "Meet Will Edwards, the Lynchburg founder of Edwards Landscape Group, learn how he has grown the business and meet the team behind the work."
  ],
  "resources": [
    "Seasonal Lawn Care Guides",
    "Explore seasonal lawn care guides for early spring, summer heat, early fall recovery and late-fall winter preparation."
  ],
  "resources/spring-to-summer-lawn-care": [
    "Spring-to-Summer Lawn Care Guide",
    "Prepare cool-season turf for summer heat with practical tips on mowing height, watering, feeding and stress from weeds or drought."
  ],
  "resources/summer-to-fall-lawn-care": [
    "Early Fall Lawn Recovery Guide",
    "Recover from summer lawn damage with an early-fall plan for assessment, aeration, overseeding, mowing, feeding and cleanup."
  ],
  "resources/winter-lawn-prep": [
    "Late-Fall Lawn Prep for Winter",
    "Prepare established cool-season turf for winter dormancy with late-fall checks on seed establishment, nutrients, watering and debris."
  ],
  "resources/winter-to-spring-lawn-care": [
    "Early Spring Lawn Care Checklist",
    "Restart lawn care after winter with a March and April checklist for debris removal, turf inspection, feeding and mowing."
  ],
  "contact": [
    "Request a Landscape Quote",
    "Request a lawn care or landscaping quote from Edwards Landscape Group, or call the Lynchburg office to discuss your property."
  ],
  "privacy": [
    "Privacy Policy & Data Practices",
    "Learn how Edwards Landscape Group collects, uses and handles personal information, website data, communications and privacy requests."
  ]
}
SEO_METADATA.update({'service-areas/'+key:[area['seo'],area['description']] for key,area in AREA_PAGES.items()})
SERVICE_HEADINGS = {
  "mowing": "Lawn mowing in Lynchburg &amp; Central Virginia",
  "aeration-seeding": "Core aeration &amp; overseeding in Lynchburg &amp; Central Virginia",
  "fertilization-weed-control": "Lawn fertilization &amp; weed control in Lynchburg &amp; Central Virginia",
  "mulching": "Mulch installation in Lynchburg &amp; Central Virginia",
  "bed-maintenance": "Garden bed maintenance in Lynchburg &amp; Central Virginia",
  "tree-shrub-care": "Tree &amp; shrub care in Lynchburg &amp; Central Virginia",
  "fall-winter-cleanup": "Fall &amp; winter yard cleanup in Lynchburg &amp; Central Virginia",
  "landscaping": "Landscape planting &amp; installation in Lynchburg &amp; Central Virginia",
  "landscape-design": "Landscape design &amp; planning in Lynchburg &amp; Central Virginia",
  "hardscaping": "Hardscaping in Lynchburg &amp; Central Virginia",
  "drainage": "Landscape drainage in Lynchburg &amp; Central Virginia"
}
RELATED_INTENT = {
  "landscaping": [
    [
      "services/drainage",
      "Landscape drainage"
    ]
  ],
  "landscape-design": [
    [
      "services/landscaping",
      "Landscape planting and installation"
    ],
    [
      "services/drainage",
      "Landscape drainage"
    ]
  ],
  "hardscaping": [
    [
      "our-work/paver-patio",
      "Paver patio project"
    ],
    [
      "our-work/terraced-retaining-walls",
      "Terraced retaining wall project"
    ],
    [
      "services/drainage",
      "Landscape drainage"
    ]
  ],
  "fall-winter-cleanup": [
    [
      "resources/winter-lawn-prep",
      "Late-fall lawn prep guide"
    ]
  ],
  "aeration-seeding": [
    [
      "resources/summer-to-fall-lawn-care",
      "Early fall lawn recovery guide"
    ]
  ],
  "fertilization-weed-control": [
    [
      "resources/winter-lawn-prep",
      "Late-fall nutrient and winter checks"
    ],
    [
      "resources/winter-to-spring-lawn-care",
      "Early spring lawn care checklist"
    ]
  ],
  "mowing": [
    [
      "resources/spring-to-summer-lawn-care",
      "Spring-to-summer lawn care guide"
    ]
  ],
  "resources/winter-to-spring-lawn-care": [
    [
      "resources/spring-to-summer-lawn-care",
      "Prepare your lawn for summer heat"
    ]
  ],
  "resources/spring-to-summer-lawn-care": [
    [
      "resources/summer-to-fall-lawn-care",
      "Recover your lawn after summer heat"
    ]
  ],
  "resources/summer-to-fall-lawn-care": [
    [
      "resources/winter-lawn-prep",
      "Late-fall checks before winter dormancy"
    ]
  ],
  "resources/winter-lawn-prep": [
    [
      "resources/winter-to-spring-lawn-care",
      "Restart lawn care in early spring"
    ]
  ]
}

def intent_links(key):
    pairs=RELATED_INTENT.get(key,[])
    return para('Explore also: '+' · '.join(link(path,label) for path,label in pairs)) if pairs else ''

def resolve_photo_slots(path,body):
    """Resolve each rendered photo to its unique page-specific website asset."""
    entries=PHOTO_ASSIGNMENTS.get(path,[])
    slots={}
    for entry in entries:
        slots.setdefault(entry['slot'],[]).append(entry)
    def resolve(match):
        tag,slot=match.group(0),match.group(1)
        options=slots.get(slot,[])
        if not options:
            raise ValueError(f'Unassigned photo slot {slot!r} on {path or "home"}')
        entry=options.pop(0)
        def attr(name,value):
            nonlocal tag
            tag=re.sub(r'(?<![\w-])'+name+r'="[^"]*"',lambda _:name+'="'+escape(str(value),quote=True)+'"',tag,count=1)
        attr('src','@'+entry['asset'])
        attr('width',entry['width'])
        attr('height',entry['height'])
        attr('alt',entry['alt'])
        if entry.get('replaced'):
            tag=re.sub(r' style="object-position:[^"]*"','',tag)
        return tag
    body=re.sub(r'<img\b[^>]*?src="@photo/([^"]+)"[^>]*>',resolve,body)
    if any(slots.values()):
        raise ValueError(f'Unused photo assignments on {path or "home"}: {list(k for k,v in slots.items() if v)}')
    return body
def page(path,body):
    body=resolve_photo_slots(path,body)
    title,desc=SEO_METADATA[path]
    # Keep the full brand by default; use the short form for longer keyword-rich titles.
    title_brand='Edwards' if path.startswith('services/') else 'Edwards Landscape' if path=='our-work/terraced-retaining-walls' else 'Edwards Landscape Group'
    canonical=canonical_url(path)
    extra_style='<link rel="stylesheet" href="@assets/founder-profile.css?v=20">' if path.startswith('resources/') else ''
    dest=ROOT/path/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    def local(m):
        key=m[2]
        if key.startswith('assets/'): target=ROOT/key; fragment=''
        else:
            slug,_,fragment=key.partition('#')
            target=ROOT/slug/'index.html'
            fragment=('#'+fragment) if fragment else ''
        return m[1]+'="'+Path(os.path.relpath(target,dest.parent)).as_posix()+fragment+'"'
    html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>'+escape(title+' | '+title_brand)+'</title><meta name="description" content="'+escape(desc,quote=True)+'"><link rel="canonical" href="'+escape(canonical,quote=True)+'">'+structured_data(path,title,body)+'<link rel="icon" href="@assets/images/brand/edwards-mark.webp"><link rel="stylesheet" href="@assets/site.css">'+extra_style+'<script defer src="@assets/site.js"></script></head><body>'+header(path)+'<main id="main" tabindex="-1">'+body+'</main>'+footer(path)+'</body></html>'
    css_version='24' if path=='service-areas' else '23' if not path else '22' if path in ('our-work/paver-patio','our-work/terraced-retaining-walls') else '21' if path=='about' else '20'
    dest.write_text(re.sub(r'(href|src)="@([^"]*)"',local,html).replace('assets/site.css"','assets/site.css?v='+css_version+'"'))

# Each entry supplies its own scope, benefit, process, FAQ, and related service.
services=[
('mowing','Lawn Mowing','Plan mowing around grass growth and how you use the lawn.','Discuss cutting height, edging, gates and where to leave clippings.','A consistent cut gives turf time to recover between visits.','Walk the mowing area and mark sprinkler heads before agreeing on a schedule.','What if the ground is wet?','Ask how soil conditions affect the next visit and how a schedule change is communicated.','fertilization-weed-control'),
('aeration-seeding','Aeration & Seeding','Identify thin turf and places where foot traffic has compacted the soil.','Review bare patches, seed selection and access for aeration equipment.','Opening compacted ground gives water and air a path into the root zone.','Map irrigation lines, discuss seed-to-soil contact and plan watering after seeding.','When can I mow after seeding?','Ask for a first-cut plan based on the grass species and seedling height.','mowing'),
('fertilization-weed-control','Fertilization & Weed Control','Start with the condition of the turf and the weeds present.','Identify target weeds and discuss soil testing before choosing treatments.','A targeted plan can address nutrient needs without treating every patch alike.','Record recent applications and review timing, label directions and re-entry information.','What should I share about previous treatments?','Bring product names and dates, especially if you plan to overseed.','aeration-seeding'),
('mulching','Mulching','Refresh planting beds with attention to depth and clearance.','Measure beds and check the existing layer before adding material.','A suitable mulch layer helps slow moisture loss around established plants.','Choose a material and agree on bed edges and space around trunks.','Does old mulch have to come out?','Its depth, condition and the planting underneath guide that decision.','bed-maintenance'),
('bed-maintenance','Bed Maintenance','Review weeds, bed edges and the needs of established plantings.','Distinguish volunteer seedlings from plants you want to keep.','Regular attention can keep crowded beds easier to manage.','Mark priority beds and talk through seasonal tasks and disposal.','Can some plants be left untouched?','Identify pollinator patches, bulbs and self-seeding plants before work begins.','mulching'),
('tree-shrub-care','Tree & Shrub Care','Discuss the form and condition of woody plants in your landscape.','Identify species, sight lines and branches near paths or structures.','Plant-specific care helps preserve natural shape and flowering wood.','Review pruning goals and confirm which work is within scope.','Should a spring-flowering shrub be pruned now?','Identify the shrub and its flowering cycle before choosing the pruning window.','bed-maintenance'),
('fall-winter-cleanup','Fall & Winter Cleanup','Prioritize leaf collection and seasonal cleanup around the property.','Separate paths and turf from beds where leaf cover is wanted.','Clearing heavy leaf mats can keep light and air reaching the lawn.','Agree on collection areas, timing and how debris will be handled.','Can leaves stay in selected beds?','Mark those beds and discuss the amount of cover suitable for the planting.','mowing'),
('landscaping','Landscaping','Discuss new plantings and landscape bed installation around the sunlight, soil, access and existing plants at your property.','Review sunlight, drainage, access and the plants already in place.','Matching plants to the site can reduce future maintenance.','Identify what stays, set priorities and discuss establishment care.','Which existing plants can stay?','Flag valued plants on a site walk and discuss how work could affect their roots.','landscape-design'),
('landscape-design','Landscape Design','Start with a plan for planting, circulation and how you want to use the outdoor space before choosing installation details.','Discuss site measurements, design priorities and preferred materials.','A shared plan helps coordinate planting and hardscape decisions.','Gather a property sketch and references, then confirm design deliverables.','Can the design accommodate work in phases?','Discuss the sequence early so access and grading are considered from the start.','hardscaping'),
('hardscaping','Hardscaping','Discuss paver patios, walkways and retaining walls around your site&#x27;s layout, slopes, drainage and installation access.','Discuss slopes, drainage, material choices and installation access.','A planned route can make entrances and outdoor gathering areas easier to use.','Review dimensions, transitions and runoff before selecting finishes.','What should I consider before choosing a patio surface?','Compare traction, maintenance, drainage and the transition to nearby doors.','landscape-design'),
('drainage','Drainage','Discuss standing water and drainage concerns around your landscape. Edwards Landscape Group holds an NDS Professional Drainage Contractor certification.','Review where water collects and how it moves across the property.','A site-specific drainage plan can help address problem areas and manage surface water.','Share where water collects, when it appears, and any existing drainage features so we can discuss the next steps.','What should I note before requesting a drainage quote?','Note where and how long water collects, especially after rain, and identify any existing drains or downspouts.','landscaping')]
groups=[('Lawn care',services[:3]),('Landscape maintenance',services[3:7]),('Landscaping and outdoor spaces',services[7:])]
extra_faqs={
 'mowing':[
  ('How often should my lawn be mowed?','Frequency depends on grass growth, weather, and the desired cutting height. Discuss a schedule that fits your lawn and season.'),
  ('Should I clear the lawn before a visit?','Please move toys, hoses, and other loose items, and let the crew know about gates, pets, and obstacles before service.')],
 'aeration-seeding':[
  ('When is a good time to aerate and seed?','Timing depends on the grass type and weather. For cool-season lawns, early fall is often a suitable time to establish new grass.'),
  ('How should I care for new seed?','Keep the seedbed consistently moist without puddling during germination, and discuss a watering and mowing plan for your lawn.')],
 'fertilization-weed-control':[
  ('Can weed control be planned around overseeding?','Yes. Product selection and timing matter because some weed-control products can interfere with new grass seed. Tell us about your seeding plans before treatment.'),
  ('When can children and pets return to the lawn?','Re-entry timing depends on the product applied. Follow the product label and the instructions provided with your treatment.')],
 'mulching':[
  ('How much mulch should be applied?','The right amount depends on the existing mulch layer, the material, and the plants in the bed. We can review depth when discussing your project.'),
  ('Should mulch touch tree trunks or plant stems?','Keep mulch away from direct contact with trunks and stems so moisture does not build up against the plant.')],
 'bed-maintenance':[
  ('What kinds of tasks can bed maintenance include?','Depending on the agreed scope, a visit may address weeds, edges, and general tidying. Discuss the specific tasks and beds you want included.'),
  ('How often do planting beds need attention?','The timing varies with plant growth, weeds, and the season. We can discuss a schedule that fits your property.')],
 'tree-shrub-care':[
  ('When is the right time to prune shrubs?','It depends on the species, flowering cycle, and purpose of the pruning. Identify the plants and your goals before choosing a time.'),
  ('Can you shape shrubs near walkways?','Tell us which plants affect access or sight lines. We can review the work and confirm what is appropriate and within scope.')],
 'fall-winter-cleanup':[
  ('What can be included in a seasonal cleanup?','Discuss leaves, seasonal debris, lawn areas, and beds when requesting a quote. The final scope depends on your property and priorities.'),
  ('What happens to the collected debris?','Debris handling depends on the agreed scope. Ask about collection and disposal options when arranging the work.')],
 'landscaping':[
  ('Can landscaping be done in stages?','A project can be discussed in phases. Sharing your priorities and budget early helps determine a practical sequence.'),
  ('How do I choose plants for my yard?','Consider sunlight, soil moisture, available space, and the care you want to provide. We can discuss options suited to the site.')],
 'landscape-design':[
  ('What should I bring to a design consultation?','A property sketch, inspiration photos, budget range, and a list of priorities can help communicate your goals.'),
  ('Can existing landscape features be included in the design?','Yes. Point out plants, paths, and other features you want to keep so they can be considered during planning.')],
 'hardscaping':[
  ('How should drainage be considered for a patio or walkway?','Discuss site slopes and where water currently flows before choosing a layout or surface. The right approach depends on the property.'),
  ('How do I prepare for a hardscaping quote?','Share approximate dimensions, the intended use, preferred materials, access constraints, and any photos or sketches.')],
 'drainage':[
  ('What information helps identify a drainage concern?','Photos after rainfall, the location of downspouts, and notes about where and how long water collects can help explain the issue.'),
  ('Is the same drainage solution right for every property?','No. The appropriate approach depends on site conditions, where water comes from, and where it can safely go. An evaluation helps define the options.')],
}
assert set(extra_faqs)=={service[0] for service in services}
by={x[0]:x for x in services}
def sl(k): return link('services/'+k,escape(by[k][1]))
def crumbs(items): return '<nav class="crumb" aria-label="Breadcrumb">'+ ' / '.join(items)+'</nav>'
def curated_photo(key):
    return photo(key,CURATED_PHOTOS[key][3])
def curated_gallery(keys,portfolio=False):
    figures=[]
    for key in keys:
        figure=curated_photo(key)
        if portfolio:
            figure=figure.replace('<figure class="photo">','<figure>').replace('</figure>','<figcaption>'+escape(CURATED_PHOTOS[key][3])+'</figcaption></figure>')
        figures.append(figure)
    return '<div class="project-gallery'+(' portfolio-gallery' if portfolio else '')+'">' + ''.join(figures) + '</div>'
def add_gallery_photos(existing,keys):
    return existing.removesuffix('</div>')+''.join(curated_photo(k) for k in keys)+'</div>'
def homepage_work_photos():
    return grid([curated_photo('striped-lawn-open-landscape'),curated_photo('terraced-planted-patio')],'two')
def hardscape_projects():
    photos=[('hardscape-walkway-highres.jpg',900,1200,'Paver walkway leading to a home'),('hardscape-patio-highres.jpg',900,1200,'Paver patio with outdoor seating'),('hardscape-retaining-highres.jpg',1200,800,'Tiered retaining walls in a wooded landscape')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def mulching_projects():
    photos=[('mulch-front-aerial.jpg',1600,1200,'Aerial view of mulched beds and shrubs in front of a home'),('mulch-walkway-highres.jpg',900,1200,'Freshly mulched beds beside a curved walkway'),('mulch-aerial-highres.jpg',1600,1200,'Aerial view of a house with mulched landscape beds')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def mowing_projects():
    photos=[('lawn-front.jpg','Aerial view of a striped lawn beside a home'),('lawn-brick.jpg','Mowed lawn and planting beds outside a brick home'),('lawn-pond.jpg','Striped lawn beside a pond')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="1200" height="900" alt="'+alt+'" loading="lazy"></figure>' for file,alt in photos)+'</div>'
def shrub_projects():
    photos=[('shrub-front.jpg',1200,900,'Aerial view of shaped shrubs and mulched beds'),('shrub-install-fixed.jpg',900,1200,'Shrubs arranged in a mulched planting bed'),('shrub-garden-fixed.jpg',900,1200,'Evergreen shrubs in a mulched landscape bed')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def landscaping_projects():
    photos=[('landscape-excavator.jpg','Crew member operating an excavator on a landscape project'),('landscape-bed-work.jpg','Crew working in a landscape bed beside a building'),('landscape-crew-work.jpg','Crew working on an outdoor project near water')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="800" height="1200" alt="'+alt+'" loading="lazy"></figure>' for file,alt in photos)+'</div>'
def drainage_projects():
    photos=[('drainage-downspout.jpg',900,1200,'Downspout connected to drainage pipe in an open trench'),('drainage-trench.jpg',900,1200,'Drainage pipes laid in trenches beside a house'),('landscaping.webp',1200,800,'Aerial view of an excavator and drainage trenches beside a house')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def service_example_gallery(key):
    existing = {
        'hardscaping': (hardscape_projects, ['paver-installation-detail','retaining-wall-construction','paver-project-aerial-in-progress']),
        'mulching': (mulching_projects, ['mulched-border-walkway','mulched-tree-bed','dormant-season-mulched-beds']),
        'mowing': (mowing_projects, ['mowing-crew-sunlit-lawn','mowing-striped-wooded-lawn','striped-lawn-sidewalk']),
        'tree-shrub-care': (shrub_projects, ['evergreen-shrubs-lawn','shaped-shrubs-driveway','mulched-tree-bed']),
        'landscaping': (landscaping_projects, ['terraced-planted-patio','brick-walkway-stone-beds','paver-walkway-front-planting']),
    }
    if key in existing:
        gallery,additions=existing[key]
        return add_gallery_photos(gallery(),additions)
    if key=='drainage':
        return drainage_projects()
    examples={
        'aeration-seeding': ['straw-covered-yard','striped-lawn-open-landscape','striped-lawn-sidewalk'],
        'fertilization-weed-control': ['mowed-lawn-residential-aerial','striped-lawn-open-landscape','striped-lawn-sidewalk'],
        'bed-maintenance': ['landscaped-front-garden','mulched-border-walkway','shaped-shrubs-driveway'],
        'fall-winter-cleanup': ['fallen-leaves-side-lawn','dormant-season-front-lawn','dormant-season-mulched-beds'],
        'landscape-design': ['terraced-planted-patio','brick-walkway-stone-beds','curved-wall-patio-aerial'],
    }
    return curated_gallery(examples[key])
def service_example_heading(key):
    return {
        'aeration-seeding':'Lawn establishment and turf examples',
        'fertilization-weed-control':'Lawn condition examples',
        'fall-winter-cleanup':'Seasonal landscape examples',
        'landscape-design':'Outdoor space examples',
    }.get(key,'Project examples')
def service_example_note(key):
    return para('These photos illustrate yard conditions and lawn work, rather than documenting an individual aeration, seeding or fertilizer application.') if key in ('aeration-seeding','fertilization-weed-control') else ''
categories=[('01 / Ongoing care','Lawn care &amp; mowing','Mowing, turf nutrition and seasonal seeding.','services#group-1','Explore lawn care'),('02 / Landscaping','Planting &amp; landscape care','Planting and installation, bed care and outdoor space planning.','services/landscaping','Explore landscape installation'),('03 / Outdoor spaces','Hardscaping','Paths, patios and the surfaces that connect them.','services/hardscaping','Explore hardscaping')]
google_reviews_url='https://www.google.com/maps/search/?api=1&amp;query=Edwards+Landscape+Group&amp;query_place_id=ChIJ657FRVRLSaIR9JOl_BJDDQo'
reviews=[
('Julianne Albert','From start to finish they were professional, quick to respond, and provided quality work.'),
('Barbara Kelly','The crew showed up on time, was hardworking from the start…'),
('Denise Rowland','Communication was excellent from day one…'),
]
def review_card(name,text):
    return '<article class="card">'+eye('5 out of 5 stars · Google review')+'<blockquote><p>“'+escape(text)+'”</p></blockquote><p>— '+escape(name)+'</p></article>'
page('',
    hero('Central Virginia',draft('Lawn care &amp; landscaping in Lynchburg, VA.'),draft('From the first spring cut to a new garden path, start with the care your property needs.'),'Homepage still image',actions(action('contact','Request a Quote'),link('services','Explore services','outline'))).replace('<section class="hero">','<section class="hero compact-hero home-hero">',1) +
    '<div class="trust"><div class="wrap"><span class="trust-item">Lynchburg, Virginia</span><span class="trust-item">Lawn care</span><span class="trust-item">Mowing</span><span class="trust-item">Aeration &amp; seeding</span><span class="trust-item">Landscaping</span><span class="trust-item">Hardscaping</span></div></div><aside class="award wrap">'+art('award-image','Lynchburg Living: The Best of Lynchburg 2027',False)+'<div>'+eye('Local recognition')+'<strong>Lynchburg Living<br>Best of Lynchburg 2027</strong></div></aside>'+
    sec(eye('Services')+heading(draft('Make the most of your outdoors.'))+grid([card(k,t,draft(p),link(dst,draft(a)+' →')) for k,t,p,dst,a in categories]))+
    sec('<div class="split">'+homepage_work_photos()+'<div>'+eye('Our work')+heading('Local work. Lasting care.')+para('See examples of freshly maintained lawns, planting beds and inviting outdoor spaces from Edwards job photos.')+link('our-work','Our Work →','outline')+'</div></div>','soft')+area()+
    sec(eye('Why choose Edwards')+heading(draft('The people behind the work.'))+grid([card('01','Communication',draft('Quote, scheduling and follow-up details.')),card('02','Local experience',draft('Verified company background.')),card('03','Customer review','“'+reviews[0][1]+'” — '+reviews[0][0]+', Google',link('about#reviews','Read customer reviews'))]),'soft')+quote())
for k,name,intro,scope,benefit,process,q,a,related in services:
    name=escape(name)
    page('services/'+k,
        hero('Service guide',SERVICE_HEADINGS[k],service_intro(intro),name+' image',actions(action('contact','Request a Quote'),tel()),crumbs([link('','Home'),link('services','Services'),name])).replace('<section class="hero">','<section class="hero service-hero">',1)+
        (sec('<div class="certification"><img src="@assets/images/credentials/nds-drainage-certification.png" width="384" height="368" alt="NDS Professional Drainage Certified Contractor badge" loading="lazy"><div>'+eye('Professional certification')+heading('NDS Professional Drainage Contractor')+para('Edwards Landscape Group has earned the NDS Professional Drainage Contractor certification.')+'</div></div>') if k=='drainage' else '')+
        sec(eye('Service details')+heading('What’s included')+grid([card('01','Scope',draft(scope)),card('02','Benefit',draft(benefit)),card('03','Process',draft(process))]))+
        sec(eye('Our work')+heading(service_example_heading(k))+service_example_note(k)+service_example_gallery(k)+link('our-work','Explore Our Work →'),'soft')+
        sec(eye('Good to know')+heading('Common questions')+''.join('<details class="faq"><summary>'+escape(question)+'</summary>'+para(escape(answer))+'</details>' for question,answer in [(q,a)]+extra_faqs[k]))+
        service_coverage()+sec(heading('Related services &amp; resources')+actions(sl(related),link('resources','Lawn Care Tips &amp; Resources'))+intent_links(k),'soft')+quote())

def filters(names):
    return '<div class="filters" role="group" aria-label="Filter by topic" hidden>'+''.join(f'<button type="button" aria-pressed="{str(x=="All").lower()}" data-filter="{x}">{x}</button>' for x in ['All']+names)+'</div>'
def patio_project():
    photos=[('patio-highres-2.jpg',1067,1600,'Paver patio and retaining wall beneath string lights'),
            ('patio-highres-3.jpg',1067,1600,'Overhead view of the finished paver patio'),
            ('patio-highres-4.jpg',1067,1600,'Patio viewed from the surrounding landscape'),
            ('patio-highres-5.jpg',1067,1600,'Entrance to the finished paver patio')]
    return '<div class="project-gallery case-study-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def terraced_wall_project():
    photos=[('terraced-wall-project-2.jpg',933,1400,'Terraced stone planting beds with shrubs on a wooded hillside'),
            ('terraced-wall-project-3.jpg',933,1400,'Close view of shrubs in the terraced decorative stone bed'),
            ('terraced-wall-project-4.jpg',933,1400,'Close view of a retaining wall and stone plantings')]
    return '<div class="project-gallery case-study-gallery">'+''.join('<figure><img src="@photo/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def project_cover(filename,width,height,alt):
    return '<figure class="photo"><img src="@photo/'+filename+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+escape(alt,quote=True)+'" loading="lazy"></figure>'
projects=[
    ('our-work/paver-patio','Paver patio transformation','We replaced the gravel in front of an existing retaining wall with pavers, creating a stable outdoor space for the family to enjoy warm evenings together.','patio-highres-1.jpg',1600,900,'Paver patio framed by retaining walls',patio_project),
    ('our-work/terraced-retaining-walls','Three-tier retaining wall &amp; landscape beds','We transformed an unusable backyard area experiencing washout into three tiered landscape beds, correcting the issue and enhancing the landscape.','terraced-wall-project-1.jpg',1400,933,'Tiered retaining walls on a wooded hillside',terraced_wall_project),
]
project_details={
    'our-work/paver-patio': (
        'From gravel to a functional patio',
        'This family had a gravel-covered area in front of their existing retaining wall and wanted a more functional outdoor space. We removed the gravel and installed pavers, leaving the retaining wall in place. The finished patio provides a stable, inviting surface for the family to gather, relax and spend warm evenings outdoors together.'
    ),
    'our-work/terraced-retaining-walls': (
        'From backyard washout to landscaped tiers',
        'The client had an unusable area in their backyard that was experiencing significant washout. We created a three-tier landscape bed using Dominion Block Cornerstone 100 retaining wall blocks in the Aspen color. The new tiers corrected the washout problem while adding structure and attractive landscaping to a previously unusable part of the backyard.'
    ),
}
for path,title,description,filename,width,height,alt,photos in projects:
    cover=project_cover(filename,width,height,alt)
    detail_heading,detail_description=project_details[path]
    page(path,
        hero('Our work',title,description,'Approved project photo',crumb=crumbs([link('','Home'),link('our-work','Our Work'),title])).replace(plate('Approved project photo'),cover)+
        sec(eye('Project details')+heading(detail_heading)+para(detail_description)+photos()+actions(link('our-work','← Back to Our Work','outline'),link('services/hardscaping','Explore hardscaping →')))+quote())
project_cards=[card('Hardscaping',title,description,link(path,'View project →'),project_cover(filename,width,height,alt)).replace('<article ', '<article data-topic="Hardscaping" ') for path,title,description,filename,width,height,alt,_ in projects]
service_overview_faqs=[
    ('Do you offer recurring lawn maintenance?','Yes. Edwards provides ongoing lawn mowing and landscape maintenance. Contact us to discuss a schedule that fits your property.'),
    ('Can I combine multiple landscaping services?','Yes. Discuss the services and priorities for your property when requesting a quote so the scope can be planned together.'),
    ('How do I request a quote?','Use the request a quote form or call (434) 942-2455. Share your property address, the services you need and your timing requirements. If you have photos, ask how to share them.'),
    ('Are you licensed and insured?','Yes. Edwards Landscape Group is licensed and insured.'),
    ('What areas do you serve?','We serve Lynchburg and surrounding Central Virginia communities, including Forest, Bedford, Amherst, Madison Heights, Franklin County and the Smith Mountain Lake area. See our full service area list and contact us to confirm availability at your address.'),
    ('What information helps prepare for a landscape project?','Provide your goals, budget range, approximate dimensions, site conditions and any access concerns. Photos or sketches can also help us understand the project.'),
]
page('services',
    hero('Services','Explore our lawn &amp; landscape services',service_intro('Find the service that fits your property, from lawn care and bed maintenance to planting, design, hardscaping and drainage.'),'Service overview',actions(action('contact','Request a Quote'),tel()))+
    ''.join(sec(eye(f'0{i} / Services')+heading(g)+grid([card('Service',escape(x[1]),draft(x[2]),sl(x[0])) for x in group]),'soft' if i==2 else '',f'group-{i}') for i,(g,group) in enumerate(groups,1))+
    sec(heading('Why choose Edwards')+grid([
        info_card('Licensed &amp; insured',para('Edwards Landscape Group is licensed and insured for your peace of mind.')),
        info_card('Locally owned',para('A Lynchburg-grown business led by Will Edwards, serving Central Virginia.')+para(link('about','Meet our team →'))),
        info_card('Care tailored to your property',para('We discuss the landscape, your priorities and service options to find an approach that fits your property.'))
    ],'why-choose-grid')+grid([
        info_card('NDS certification',para('Edwards Landscape Group holds NDS Professional Drainage Contractor certification.')),
        info_card('RLD certification',rld_details())
    ],'why-cert-grid'),'soft','why-choose-edwards')+
    sec(heading('Our process')+grid([
        card('01','Request a quote','Tell us about your property, the services you are interested in and your goals.'),
        card('02','Review your property','Discuss site conditions, access, priorities and the work you have in mind.'),
        card('03','Agree on a plan','Review the proposed service scope, quote and schedule before work begins.'),
        card('04','Work and follow-up','The crew completes the agreed work and communicates any follow-up or care needs.'),
    ],'two'),'','our-process')+
    sec(heading('Featured projects')+para('Explore two completed hardscaping projects from our portfolio.')+grid(project_cards,'gallery')+para(link('our-work','See all projects →')),'soft','featured-projects')+
    sec(heading('Customer reviews')+para('A few words from customers who shared their experiences on Google.')+grid([review_card(name,excerpt) for name,excerpt in reviews])+'<div class="actions"><a class="outline" href="'+google_reviews_url+'">See our Google profile ↗</a></div>','','reviews')+
    service_coverage()+
    sec(heading('Frequently asked questions')+''.join('<details class="faq"><summary>'+escape(question)+'</summary>'+para(escape(answer))+'</details>' for question,answer in service_overview_faqs),'soft','service-faqs')+quote())
page('our-work',
    hero('Our work',draft('Our landscape project gallery'),draft('Explore Edwards job photos of lawns, planting beds, patios and retaining walls, from work in progress to finished landscapes.'),'Our Work image')+
    sec(eye('Project gallery')+heading('Browse projects')+grid(project_cards,'gallery'))+
    sec(heading('More from our work')+curated_gallery(['mowing-crew-sunlit-lawn','mulched-front-beds-aerial','landscaped-front-garden','terraced-planted-patio','paver-walkway-front-planting','curved-wall-patio-aerial','paver-installation-detail','curved-gravel-base-wall','retaining-wall-construction']),'soft','more-work')+
    sec('<div class="split">'+plate('Featured project')+'<div>'+eye('Featured project')+heading(draft('From first idea to finished landscape.'))+para('Explore our landscape and hardscape services to discuss the outdoor improvements you have in mind.')+link('services','Browse services →')+'</div></div>','soft')+quote())
def area_card(slug,location):
    name=escape(location['name'])
    return '<article class="card area-card"><h3>'+name+'</h3>'+para(escape(location['summary']))+link('service-areas/'+slug,'Explore '+name+' services')+'</article>'

def additional_area_list():
    return ('<div class="area-communities" id="additional-communities">'+heading('Additional communities we serve')+
            '<ul class="pills area-additional-list">'+''.join(
                '<li id="coverage-'+slug+'" tabindex="-1">'+escape(name)+', VA</li>'
                for slug,name in ADDITIONAL_AREAS.items())+'</ul>'+
            para('Contact us with your property address to confirm availability.')+action('contact','Request a Quote')+'</div>')

def area_service_groups():
    return grid([info_card(escape(title),'<ul class="area-service-links">'+''.join('<li>'+sl(s[0])+'</li>' for s in group)+'</ul>') for title,group in groups],'area-service-grid')

def area_faqs(items):
    return ''.join('<details class="faq"><summary>'+escape(question)+'</summary>'+para(escape(answer))+'</details>' for question,answer in items)

area_hub_faqs=[
    ('Do you serve properties outside these communities?','If your property is near one of our listed service areas, contact us with your address and the work you need. We will confirm whether we can serve your location.'),
    ('How do I confirm service availability?','Request a quote with your property address, the services you are considering and any access or timing requirements. Our team can review the location and scope before scheduling.'),
    ('Are recurring lawn maintenance services available in my area?','Edwards offers recurring lawn mowing and landscape maintenance. Availability and scheduling depend on your address and the work requested; discuss your needs when requesting a quote.'),
]
page('service-areas',
    sec(crumbs([link('','Home'),'Service Areas'])+'<h1>Proudly serving Central Virginia</h1>'+
        para('Edwards Landscape Group provides lawn care, landscape maintenance, design, hardscaping and drainage in Lynchburg and surrounding communities. Confirm availability for your property.')+
        actions(action('contact','Request a Quote'),tel())+
        '<div class="area-communities">'+heading('Communities we serve')+
        grid([area_card(slug,location) for slug,location in AREA_PAGES.items()],'area-card-grid')+'</div>'+additional_area_list(),'soft area-hub','service-areas')+
    sec(heading('Services available in our area')+para('Explore our services, then contact us to confirm which options are available at your address.')+area_service_groups()+actions(link('services','Browse all services','outline')),'','area-services')+
    sec(heading('Frequently asked questions')+area_faqs(area_hub_faqs),'soft','area-faqs')+quote())

def area_other_links(current):
    return coverage_links(current)

for slug,location in AREA_PAGES.items():
    name=escape(location['name'])
    # Existing company photography illustrates service types; do not claim that it was taken in this location.
    visual=photo(location['image'],location['image_alt'],True).replace('<figure class="photo">','<figure class="photo area-hero-photo">')
    local_hero=hero('Service area · Virginia',escape(location['h1']),escape(location['hero']),'Area photo',
        actions(action('contact','Request a Quote'),tel()),crumbs([link('','Home'),link('service-areas','Service Areas'),name])).replace('<section class="hero">','<section class="hero area-location-hero">',1).replace(plate('Area photo'),visual)
    page('service-areas/'+slug,
        local_hero+
        sec('<div class="area-location-note">'+para('Service availability is confirmed by address and scope.')+'</div>'+
            '<div class="area-planning-layout"><div>'+heading(escape(location['planning_title']))+para(escape(location['planning_text']))+'</div>'+
            '<div>'+heading(escape(location['priority_title']))+para(escape(location['priority_text']))+
            '<ul class="area-priorities">'+''.join('<li>'+escape(priority)+'</li>' for priority in location['priorities'])+'</ul></div></div>','','property-care')+
        sec(heading('Explore services for your '+name+' property')+para('Choose the services you would like to discuss. Availability depends on your address, site and requested work.')+area_service_groups(),'soft','area-services')+
        sec(heading('Questions about service in '+name)+area_faqs(location['faqs']),'','area-faqs')+
        sec(heading('Explore other service areas')+area_other_links(slug)+para(link('service-areas','See all service areas →')),'soft','other-service-areas')+
        sec(heading(escape(location['cta_title']))+para(escape(location['cta_body']))+actions(action('contact','Request a Quote'),tel()),'quote'))
page('about',
    hero('About Edwards Landscape Group',draft('Local people. Thoughtful landscape care.'),draft("A Lynchburg-grown landscape company led by founder Will Edwards and the team behind the work."),'About crew image').replace('<section class="hero">','<section class="hero compact-hero about-hero">',1)+
    sec('<div class="split"><div>'+eye('Founder &amp; owner')+heading('Meet Will Edwards')+para(draft("Will Edwards is a young business owner from Lynchburg, Virginia, and the founder of Edwards Landscape Group. Over the years, he has grown Edwards Landscape Group into a local team that helps homeowners with everything from routine lawn care and landscape maintenance to planting and hardscaping projects."))+para(draft("Will's approach is simple: show up prepared, communicate clearly and pay attention to the details. As the company has grown, he has kept that local, personal approach at the center of the work."))+'</div><figure class="photo founder-headshot"><img src="@photo/will-headshot.jpg" width="840" height="1050" alt="Will Edwards, founder and owner of Edwards Landscape Group" loading="lazy"></figure></div>','','william-edwards')+
    sec('<div class="split">'+plate('Team photo')+'<div>'+eye('The people behind the work')+heading('Meet the crew')+para(draft("The Edwards crew brings that approach to the properties it cares for, from regular lawn maintenance to larger landscape projects. Meet the people behind the work and see the finished outdoor spaces they help create."))+link('our-work','See our projects →')+'</div></div>','soft')+
    sec(eye('What to expect')+heading(draft('From first conversation to follow-up.'))+grid([card('01','Quote',draft('Tell us about your property and the work you have in mind. We discuss your goals, timing and service options.')),card('02','Scheduling &amp; work',draft('Once the scope is agreed, we coordinate scheduling and property access so the crew can arrive prepared.')),card('03','Follow-up',draft('After the work, we discuss next steps and any ongoing care your landscape may need.'))]))+
    sec(eye('Local work, real feedback')+heading('Customer reviews')+para('A few words from customers who shared their experiences on Google.')+grid([review_card(name,excerpt) for name,excerpt in reviews])+'<div class="actions"><a class="outline" href="'+google_reviews_url+'">See our Google profile ↗</a></div>','soft','reviews')+area()+quote())

articles=[
('resources/summer-to-fall-lawn-care','Summer to Fall Lawn Care: Early Fall Recovery','2026-10-05','Seasonal care','aeration-seeding','Turf recovery after summer stress'),
('resources/spring-to-summer-lawn-care','Spring to Summer Lawn Care: A Healthy Transition','2026-05-05','Lawn care','mowing','Preparing the lawn for summer heat'),
('resources/winter-to-spring-lawn-care','From Winter to Spring: Smart Lawn Care for a Strong Start','2026-02-15','Seasonal care','fertilization-weed-control','Assessing turf as growth resumes'),
('resources/winter-lawn-prep','Late-Fall Lawn Prep: Getting Ready for Winter','2025-11-28','Seasonal care','fertilization-weed-control','Preparing turf for colder conditions')]
topics=['Lawn care','Seasonal care']
articlecards=[]
article_photos=[
    ('summer-fall','Green lawn bordered by shrubs and trees with early autumn foliage'),
    ('spring-summer','Sunlit green lawn beneath shade trees next to a planting bed'),
    ('winter-spring','Aerial view of a residential lawn with crosshatched mowing stripes'),
    ('winter-prep','Person using a broadcast spreader on a lawn with fallen autumn leaves'),
]
for (path,title,date,topic,related,focus),(image,image_alt) in zip(articles,article_photos):
    articlecards.append(card(topic,escape(title),f'<time datetime="{date}">{date}</time>',link(path,'Read article: '+escape(title)),photo(image,image_alt)).replace('<article ',f'<article data-topic="{topic}" '))
    content=(ROOT/'content'/(path.split('/')[-1]+'.html')).read_text(encoding='utf-8')
    content=content.replace('</article></div>',founder_profile(path)+'</article></div>',1)
    page(path,
         hero(topic,escape(title),f'<time datetime="{date}">{date}</time>'+article_byline(path),'Article header image',crumb=crumbs([link('','Home'),link('resources','Resources')])).replace(plate('Article header image'),photo(image,image_alt))+
         sec(content+heading('Related service')+sl(related)+intent_links(path)+para(link('resources','Back to all resources →')))+quote())
page('resources',
     hero('Resources','Seasonal lawn care guides',draft('Choose a guide for early spring, summer heat, early fall lawn recovery or late-fall winter preparation.'),'Resources header image')+
     sec(eye('Browse by topic')+heading(draft('Advice for every season.'))+filters(topics)+grid(articlecards))+quote())
def field(id,label,kind='text',auto='',options=None):
    required = id!='referral'
    attrs=f'id="{id}" aria-describedby="{id}-error"'+(' required' if required else '')+(f' autocomplete="{auto}"' if auto else '')
    control=(f'<select {attrs}><option value="">{options[0]}</option>'+''.join('<option>'+escape(x)+'</option>' for x in options[1:])+'</select>') if options else f'<input type="{kind}" {attrs}>'
    return '<div class="field"><label for="'+id+'">'+label+(' *' if required else '')+'</label>'+control+f'<span class="error" id="{id}-error"></span></div>'
def check(s): return '<label class="check"><input type="checkbox"><span>'+s+'</span></label>'
fields=[field('first','First Name',auto='given-name'),field('last','Last Name',auto='family-name'),field('email','Email Address','email','email'),field('phone','Phone Number','tel','tel'),field('address','Address',auto='street-address'),field('budget','Estimated Budget',options=['Select a budget range','$0 - $5k','$5k - $10k','$10k - $25k','$25k - $50k','$50k - $75k','$75k - $100k','$100k+']),field('referral','How did you hear about us?',options=['Select an option','Referral','Google','Word of Mouth','Social Media','Mail'])]
checks=['Aeration and Seeding','Bed Maintenance','Seasonal Cleanup','Fertilization and Weed Control','Drainage','Landscape Design','Hardscaping','Mulching','Tree and Shrub Care','Weekly Mowing','Grading and Land Clearing','New Landscape Installs']
# The review CAPTCHA is local; replace it with Web3Forms hCaptcha at launch.
spam_controls = "<input type=\"checkbox\" name=\"botcheck\" hidden tabindex=\"-1\" autocomplete=\"off\" style=\"display:none\"><div class=\"captcha-preview\"><label class=\"check\" for=\"captcha-preview\"><input type=\"checkbox\" id=\"captcha-preview\" required aria-describedby=\"captcha-preview-note captcha-preview-error\"><span>I'm human *</span></label><p id=\"captcha-preview-note\">hCaptcha preview only — no live verification.</p><span class=\"error\" id=\"captcha-preview-error\"></span></div>"
form='<form id="quote-form"><p>Fields marked * are required. This preview does not send or save your information.</p>'+grid(fields,'two')+'<fieldset><legend>Which service(s) are you interested in?</legend>'+grid([check(x) for x in checks],'two')+'</fieldset><div class="field"><label for="message">Message</label><textarea id="message" rows="5"></textarea></div>'+check('I have a hard deadline for this project.')+check("I agree to receive service-related text messages from Edwards Landscape Group (optional).")+para("Message frequency varies. Message and data rates may apply. Reply STOP or contact us to opt out. Consent is not required to request a quote or purchase services. See our "+link('privacy','privacy policy')+'.')+spam_controls+'<button class="btn" id="review" type="button" hidden>Check quote request</button><noscript>Enable JavaScript to check the form locally. Nothing will be sent.</noscript><p role="status" id="status"></p></form>'
page('contact',
     sec(eye('Contact Edwards')+'<h1>Request a Quote</h1>'+para(draft('Tell us what you need and where your property is.'))+ '<div class="contact-grid">'+form+'<aside class="note">'+eye('Prefer to call?')+heading('Lynchburg, Virginia')+tel()+para(BUSINESS_HOURS_LABEL)+'</aside></div>','soft'))
privacy_content=(ROOT/'content/privacy-policy.html').read_text(encoding='utf-8')
page('privacy',
     sec(eye('Edwards Landscape Group')+'<h1>Privacy policy</h1>'+
         '<div class="article-intro">'+para("This policy explains how Edwards Landscape Group, Inc. handles the information you share when browsing the operational website, contacting us or requesting services.")+
         para('<strong>Last revised:</strong> <time datetime="2026-12-24">December 24, 2026</time>')+
         para("Review preview: the quote form checks entries locally and does not transmit or save them. This redesign does not load the operational website's advertising tags or quote-submit integration. The hosting provider may still receive technical request information when you visit the hosted preview.")+'</div>'+privacy_content))

