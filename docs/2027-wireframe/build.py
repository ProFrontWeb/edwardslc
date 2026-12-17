"""Generate the offline-friendly review pages from shared templates. Not a production deploy."""
import base64, io, os, re, sys
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
if not (ROOT/'assets/site.css').exists():
    ROOT = ROOT.parents[1] / 'outputs/edwards-2027'
ASSETS = ROOT / 'assets'
ASSETS.mkdir(parents=True, exist_ok=True)
if len(sys.argv)>1:
    from PIL import Image
    ref = Path(sys.argv[1]).expanduser().read_text()
    for key, size in [('edwards-mark',120), ('edwards-logo',400), ('award-image',200)]:
        encoded = re.search('--'+key+r':url\("data:image/[^;]+;base64,([^"]+)',ref)[1]
        im = Image.open(io.BytesIO(base64.b64decode(encoded)))
        im.thumbnail((size,size))
        im.save(ASSETS/(key+'.webp'), 'WEBP', quality=88)

def art(key, alt, lazy=True):
    w,h={'edwards-mark':(119,120),'edwards-logo':(400,225),'award-image':(200,200)}[key]
    return f'<img class="{key}" src="@assets/{key}.webp" width="{w}" height="{h}" alt="{alt}"'+(' loading="lazy"' if lazy else '')+'>'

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
 'Homepage still image':('crew-home','Edwards crew member working in a landscape bed'),
 'Service overview':('crew-pavers-full','Edwards crew working on a paver walkway'),
 'Gallery cover':('hardscaping','Stone hardscaping project'),
 'Owner portrait':('owner','William Edwards, owner'),
 'Owner photo':('owner','William Edwards, owner'),
 'Team photo':('team-group','Edwards Landscape Group team outdoors'),
 'Approved project photo':('landscaping','Landscaped yard'),
 'Featured project':('hardscaping','Stone hardscaping project'),
 'Turf project image':('mowing','Freshly mowed lawn'),
 'Planting project image':('landscaping','Landscaped yard'),
 'Outdoor surface project image':('hardscaping','Stone patio'),
 'Garden bed project image':('bed-maintenance','Landscape bed maintenance'),
 'Resources header image':('mowing','Freshly mowed lawn'),
 'Lawn Mowing image':('lawn-hero','Mowed lawn with curved stripes and mountain views'),
 'Aeration &amp; Seeding image':('aeration-seeding','Lawn aeration and seeding'),
 'Fertilization &amp; Weed Control image':('fertilization-weed-control','Lawn fertilization and weed control'),
 'Mulching image':('mulching','Mulched landscape beds'),
 'Bed Maintenance image':('bed-maintenance','Landscape bed maintenance'),
 'Tree &amp; Shrub Care image':('shrub-hero','Trees and shrubs in a mulched landscape bed'),
 'Fall &amp; Winter Cleanup image':('fall-winter-cleanup','Seasonal landscape cleanup'),
 'Hardscaping image':('hardscape-banner-highres','Edwards crew member working with pavers'),
 'Landscaping image':('crew-landscaping','Edwards crew working in a garden bed'),
 'Landscape Design image':('landscape-design','Landscape design project'),
 'Drainage image':('drainage-banner-generated','AI-generated illustration of a residential drainage installation'),
}
def photo(key,alt,eager=False):
    if key=='crew-home':
        return '<figure class="photo"><img src="@assets/photos/crew-home-highres.jpg" width="800" height="1200" alt="'+escape(alt,quote=True)+'" style="object-position:center 30%" fetchpriority="high"></figure>'
    if key in ('crew-planting','crew-landscaping','crew-pavers-full'):
        dimensions={'crew-planting':(800,1200),'crew-landscaping':(800,1200),'crew-pavers-full':(1440,805)}
        width,height=dimensions[key]
        position=' style="object-position:center 58%"' if key!='crew-pavers-full' else ''
        loading=' fetchpriority="high"' if eager else ' loading="lazy"'
        return '<figure class="photo"><img src="@assets/photos/'+key+'.jpg" width="'+str(width)+'" height="'+str(height)+'" alt="'+escape(alt,quote=True)+'"'+position+loading+'></figure>'
    if key=='shrub-hero':
        return '<figure class="photo"><img src="@assets/photos/shrub-hero-fixed.jpg" width="900" height="1200" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='lawn-hero':
        return '<figure class="photo"><img src="@assets/photos/lawn-hero.jpg" width="1200" height="900" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='hardscape-patio':
        return '<figure class="photo"><img src="@assets/photos/hardscape-patio.jpg" width="1360" height="1440" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='hardscape-banner-highres':
        return '<figure class="photo"><img src="@assets/photos/hardscape-banner-highres.jpg" width="1600" height="1364" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='drainage-banner-generated':
        return '<figure class="photo"><img src="@assets/photos/drainage-banner-generated.jpg" width="1600" height="900" alt="'+escape(alt,quote=True)+'" fetchpriority="high"></figure>'
    if key=='owner':
        return '<figure class="photo owner-photo"><img src="@assets/photos/will-headshot-updated.jpg" width="776" height="858" alt="'+escape(alt,quote=True)+'" loading="lazy"></figure>'
    if key=='team-group':
        return '<figure class="photo"><img src="@assets/photos/edwards-team.jpg" width="1440" height="960" alt="'+escape(alt,quote=True)+'" loading="lazy"></figure>'
    return '<figure class="photo"><img src="@assets/photos/'+key+'.webp" width="1200" height="800" alt="'+escape(alt,quote=True)+'"'+(' fetchpriority="high"' if eager else ' loading="lazy"')+'></figure>'
def plate(label):
    if label in images:
        key,alt=images[label]
        return photo(key,alt,label=='Homepage still image')
    return '<figure><div class="plate" aria-hidden="true"></div><figcaption>'+draft(label)+'</figcaption></figure>'
def action(path,label): return link(path,draft(label)+' <span aria-hidden="true">↗</span>','btn')
def tel(label='Call (434) 942-2455'):
    if label.startswith('Call '): label='<span class="call-short">Call Edwards</span><span class="call-full">'+label+'</span>'
    return f'<a class="call" href="tel:+14349422455">{label}</a>'
def actions(*xs): return '<div class="actions">'+''.join(xs)+'</div>'
def hero(k,title,body,media,buttons='',crumb=''):
    return '<section class="hero"><div class="hero-copy">'+crumb+eye(k)+'<h1>'+title+'</h1>'+para(body)+buttons+'</div>'+plate(media)+'</section>'
def quote(): return sec(eye('Request a quote')+heading(draft('Tell us about your property.'))+action('contact', 'Request a Quote'),'quote')
areas=['Lynchburg','Forest','Bedford','Amherst','Madison Heights','Smith Mountain Lake']
def area(): return sec(eye('Service areas')+heading(draft('Lynchburg &amp; Central Virginia.'))+para(draft('Confirm service availability at your address.'))+'<ul class="pills">'+''.join('<li>'+x+'</li>' for x in areas)+'</ul>','', 'service-areas')
nav=[('services','Services'),('gallery','Our Work'),('#service-areas','Service Areas'),('about','About'),('blog','Resources')]
def navlinks(items,current):
    return ''.join(link(k,s).replace(' href=', ' aria-current="page" href=') if k==current else link(k,s) for k,s in items)
def header(current):
    brand=link('',art('edwards-mark','',False)+'<span>EDWARDS<small>LANDSCAPE GROUP</small></span>','brand')
    links=navlinks(nav,current)
    return '<a class="skip" href="#main">Skip to content</a><header><div class="head wrap">'+brand+'<nav class="wide" aria-label="Main navigation">'+links+'</nav><details class="menu"><summary>Menu</summary><nav aria-label="Mobile navigation">'+links+'</nav></details><div class="head-actions">'+tel() +action('contact','Request a Quote')+'</div></div></header>'
def footer(current):
    instagram='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
    facebook='<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1v-2c0-.9.3-1.5 1.6-1.5h1.7V3.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.5-4 4.2v2.2H7.7V13h2.7v8h3.1z"/></svg>'
    return '<footer><div class="wrap foot"><div>'+art('edwards-logo','Edwards Landscape Group, Inc.')+para(draft('Lawn and landscape care for Central Virginia.'))+para('Lynchburg, Virginia<br>'+tel('(434) 942-2455'))+'<div class="social"><a href="https://www.instagram.com/edwardslandscapegroup/" aria-label="Instagram">'+instagram+'</a><a href="https://www.facebook.com/profile.php?id=61571902403468" aria-label="Facebook">'+facebook+'</a></div></div><div>'+eye('Explore')+'<nav aria-label="Footer">'+navlinks([nav[0],nav[1],nav[3],nav[4],('contact','Contact'),('privacy','Privacy policy')],current)+'</nav>'+eye('Accreditation')+'<a class="seal" href="https://www.bbb.org/us/va/lynchburg/profile/lawn-care/edwards-landscape-group-inc-0613-90039688/#sealclick"><img src="@assets/bbb.png" width="200" height="65" loading="lazy" alt="Edwards Landscape Group BBB business profile"></a>'+para('Hours: Monday–Saturday, 8 am–5 pm')+'</div></div></footer>'
def page(path,title,desc,body):
    dest=ROOT/path/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    def local(m):
        key=m[2]
        if key.startswith('assets/'): target=ROOT/key; fragment=''
        else:
            slug,_,fragment=key.partition('#')
            target=ROOT/slug/'index.html'
            fragment=('#'+fragment) if fragment else ''
        return m[1]+'="'+os.path.relpath(target,dest.parent)+fragment+'"'
    html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>'+escape(title)+' | Edwards Landscape Group</title><meta name="description" content="'+escape(desc,quote=True)+'"><link rel="icon" href="@assets/edwards-mark.webp"><link rel="stylesheet" href="@assets/site.css"><script defer src="@assets/site.js"></script></head><body>'+header(path)+'<main id="main" tabindex="-1">'+body+'</main>'+footer(path)+'</body></html>'
    dest.write_text(re.sub(r'(href|src)="@([^"]*)"',local,html).replace('assets/site.css"','assets/site.css?v=12"'))

# Each entry supplies its own scope, benefit, process, FAQ, and related service.
services=[
('mowing','Lawn Mowing','Plan mowing around grass growth and how you use the lawn.','Discuss cutting height, edging, gates and where to leave clippings.','A consistent cut gives turf time to recover between visits.','Walk the mowing area and mark sprinkler heads before agreeing on a schedule.','What if the ground is wet?','Ask how soil conditions affect the next visit and how a schedule change is communicated.','fertilization-weed-control'),
('aeration-seeding','Aeration & Seeding','Identify thin turf and places where foot traffic has compacted the soil.','Review bare patches, seed selection and access for aeration equipment.','Opening compacted ground gives water and air a path into the root zone.','Map irrigation lines, discuss seed-to-soil contact and plan watering after seeding.','When can I mow after seeding?','Ask for a first-cut plan based on the grass species and seedling height.','mowing'),
('fertilization-weed-control','Fertilization & Weed Control','Start with the condition of the turf and the weeds present.','Identify target weeds and discuss soil testing before choosing treatments.','A targeted plan can address nutrient needs without treating every patch alike.','Record recent applications and review timing, label directions and re-entry information.','What should I share about previous treatments?','Bring product names and dates, especially if you plan to overseed.','aeration-seeding'),
('mulching','Mulching','Refresh planting beds with attention to depth and clearance.','Measure beds and check the existing layer before adding material.','A suitable mulch layer helps slow moisture loss around established plants.','Choose a material and agree on bed edges and space around trunks.','Does old mulch have to come out?','Its depth, condition and the planting underneath guide that decision.','bed-maintenance'),
('bed-maintenance','Bed Maintenance','Review weeds, bed edges and the needs of established plantings.','Distinguish volunteer seedlings from plants you want to keep.','Regular attention can keep crowded beds easier to manage.','Mark priority beds and talk through seasonal tasks and disposal.','Can some plants be left untouched?','Identify pollinator patches, bulbs and self-seeding plants before work begins.','mulching'),
('tree-shrub-care','Tree & Shrub Care','Discuss the form and condition of woody plants in your landscape.','Identify species, sight lines and branches near paths or structures.','Plant-specific care helps preserve natural shape and flowering wood.','Review pruning goals and confirm which work is within scope.','Should a spring-flowering shrub be pruned now?','Identify the shrub and its flowering cycle before choosing the pruning window.','bed-maintenance'),
('fall-winter-cleanup','Fall & Winter Cleanup','Prioritize leaf collection and seasonal cleanup around the property.','Separate paths and turf from beds where leaf cover is wanted.','Clearing heavy leaf mats can keep light and air reaching the lawn.','Agree on collection areas, timing and how debris will be handled.','Can leaves stay in selected beds?','Mark those beds and discuss the amount of cover suitable for the planting.','mowing'),
('landscaping','Landscaping','Plan planting and bed changes around the conditions of your site.','Review sunlight, drainage, access and the plants already in place.','Matching plants to the site can reduce future maintenance.','Identify what stays, set priorities and discuss establishment care.','Which existing plants can stay?','Flag valued plants on a site walk and discuss how work could affect their roots.','landscape-design'),
('landscape-design','Landscape Design','Turn goals for circulation, planting and outdoor use into a plan.','Discuss site measurements, design priorities and preferred materials.','A shared plan helps coordinate planting and hardscape decisions.','Gather a property sketch and references, then confirm design deliverables.','Can the design accommodate work in phases?','Discuss the sequence early so access and grading are considered from the start.','hardscaping'),
('hardscaping','Hardscaping','Evaluate the layout and function of paths, patios and outdoor surfaces.','Discuss slopes, drainage, material choices and installation access.','A planned route can make entrances and outdoor gathering areas easier to use.','Review dimensions, transitions and runoff before selecting finishes.','What should I consider before choosing a patio surface?','Compare traction, maintenance, drainage and the transition to nearby doors.','landscape-design'),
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
def beforeafter(): return grid([photo('mowing','Mowed lawn'),photo('landscaping','Landscaped yard')],'two')
def hardscape_projects():
    photos=[('hardscape-walkway-highres.jpg',900,1200,'Paver walkway leading to a home'),('hardscape-patio-highres.jpg',900,1200,'Paver patio with outdoor seating'),('hardscape-retaining-highres.jpg',1200,800,'Tiered retaining walls in a wooded landscape')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def mulching_projects():
    photos=[('mulch-front-aerial.jpg',1600,1200,'Aerial view of mulched beds and shrubs in front of a home'),('mulch-walkway-highres.jpg',900,1200,'Freshly mulched beds beside a curved walkway'),('mulch-aerial-highres.jpg',1600,1200,'Aerial view of a house with mulched landscape beds')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def mowing_projects():
    photos=[('lawn-front.jpg','Aerial view of a striped lawn beside a home'),('lawn-brick.jpg','Mowed lawn and planting beds outside a brick home'),('lawn-pond.jpg','Striped lawn beside a pond')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="1200" height="900" alt="'+alt+'" loading="lazy"></figure>' for file,alt in photos)+'</div>'
def shrub_projects():
    photos=[('shrub-front.jpg',1200,900,'Aerial view of shaped shrubs and mulched beds'),('shrub-install-fixed.jpg',900,1200,'Shrubs arranged in a mulched planting bed'),('shrub-garden-fixed.jpg',900,1200,'Evergreen shrubs in a mulched landscape bed')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def landscaping_projects():
    photos=[('landscape-excavator.jpg','Crew member operating an excavator on a landscape project'),('landscape-bed-work.jpg','Crew working in a landscape bed beside a building'),('landscape-crew-work.jpg','Crew working on an outdoor project near water')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="800" height="1200" alt="'+alt+'" loading="lazy"></figure>' for file,alt in photos)+'</div>'
def drainage_projects():
    photos=[('drainage-downspout.jpg',900,1200,'Downspout connected to drainage pipe in an open trench'),('drainage-trench.jpg',900,1200,'Drainage pipes laid in trenches beside a house'),('drainage-aerial.jpg',1200,900,'Aerial view of a residential drainage project')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
categories=[('01 / Ongoing care','Lawn care &amp; mowing','Mowing, turf nutrition and seasonal seeding.','services#group-1','Explore lawn care'),('02 / Landscaping','Landscape design &amp; care','Planting, bed care and the design of outdoor spaces.','services#group-3','Explore landscaping'),('03 / Outdoor spaces','Hardscaping','Paths, patios and the surfaces that connect them.','services/hardscaping','Explore hardscaping')]
google_reviews_url='https://www.google.com/maps/search/?api=1&amp;query=Edwards+Landscape+Group&amp;query_place_id=ChIJ657FRVRLSaIR9JOl_BJDDQo'
reviews=[
('Julianne Albert','From start to finish they were professional, quick to respond, and provided quality work.'),
('Barbara Kelly','The crew showed up on time, was hardworking from the start…'),
('Denise Rowland','Communication was excellent from day one…'),
]
def review_card(name,text):
    return '<article class="card">'+eye('5 out of 5 stars · Google review')+'<blockquote><p>“'+escape(text)+'”</p></blockquote><p>— '+escape(name)+'</p></article>'
page('','Lawn care & landscaping in Lynchburg, VA','Review the Lynchburg lawn care and landscaping homepage wireframe.',
    hero('Central Virginia',draft('Lawn care &amp; landscaping in Lynchburg, VA.'),draft('From the first spring cut to a new garden path, start with the care your property needs.'),'Homepage still image',actions(action('contact','Request a Quote'),link('services','Explore services','outline'))) +
    '<div class="trust"><div class="wrap"><span class="trust-item">Lynchburg, Virginia</span><span class="trust-item">Lawn care</span><span class="trust-item">Mowing</span><span class="trust-item">Aeration &amp; seeding</span><span class="trust-item">Landscaping</span><span class="trust-item">Hardscaping</span></div></div><aside class="award wrap">'+art('award-image','Lynchburg Living: The Best of Lynchburg 2027',False)+'<div>'+eye('Local recognition')+'<strong>Lynchburg Living<br>Best of Lynchburg 2027</strong></div></aside>'+
    sec(eye('Services')+heading(draft('Make the most of your outdoors.'))+grid([card(k,t,draft(p),link(dst,draft(a)+' →')) for k,t,p,dst,a in categories]))+
    sec('<div class="split">'+beforeafter()+'<div>'+eye('Featured project')+heading(draft('Local work. Lasting care.'))+para(draft('Project location, original condition and completed work.'))+link('gallery','Our Work →','outline')+'</div></div>','soft')+area()+
    sec(eye('Why choose Edwards')+heading(draft('The people behind the work.'))+grid([card('01','Communication',draft('Quote, scheduling and follow-up details.')),card('02','Local experience',draft('Verified company background.')),card('03','Customer review','“'+reviews[0][1]+'” — '+reviews[0][0]+', Google',link('about#reviews','Read customer reviews'))]),'soft')+quote())
page('services','Lawn care, landscaping & drainage services in Lynchburg','Browse lawn care, landscape maintenance, drainage and outdoor design services in Lynchburg.',
    hero('Services', 'Lawn care &amp; landscaping services',draft('Choose a service to see what to discuss when requesting a quote in Lynchburg.'),'Service overview')+''.join(sec(eye(f'0{i} / Services')+heading(g)+grid([card('Service',escape(x[1]),draft(x[2]),sl(x[0])) for x in group]),'soft' if i==2 else '',f'group-{i}') for i,(g,group) in enumerate(groups,1))+quote())
for k,name,intro,scope,benefit,process,q,a,related in services:
    name=escape(name)
    page('services/'+k,by[k][1]+' in Lynchburg, VA',intro+' Lynchburg service-page wireframe.',
        hero('Service guide',draft(name+' in Lynchburg, VA.'),draft(intro),name+' image',actions(action('contact','Request a Quote'),tel()),crumbs([link('','Home'),link('services','Services'),name]))+
        (sec('<div class="certification"><img src="@assets/nds-certified-badge.png" width="384" height="368" alt="NDS Professional Drainage Certified Contractor badge" loading="lazy"><div>'+eye('Professional certification')+heading('NDS Professional Drainage Contractor')+para('Edwards Landscape Group has earned the NDS Professional Drainage Contractor certification.')+'</div></div>') if k=='drainage' else '')+
        sec(eye('Service details')+heading('What’s included')+grid([card('01','Scope',draft(scope)),card('02','Benefit',draft(benefit)),card('03','Process',draft(process))]))+
        sec(eye('Our work')+heading('Project examples')+(hardscape_projects() if k=='hardscaping' else mulching_projects() if k=='mulching' else mowing_projects() if k=='mowing' else shrub_projects() if k=='tree-shrub-care' else landscaping_projects() if k=='landscaping' else drainage_projects() if k=='drainage' else beforeafter())+link('gallery','Explore Our Work →'),'soft')+
        sec(eye('Good to know')+heading('Common questions')+''.join('<details class="faq"><summary>'+escape(question)+'</summary>'+para(escape(answer))+'</details>' for question,answer in [(q,a)]+extra_faqs[k]))+
        area()+sec(heading('Related services &amp; resources')+actions(sl(related),link('blog','Lawn Care Tips &amp; Resources')),'soft')+quote())

gallery=[('Lawn care','Turf project','mowing'),('Landscaping','Planting project','landscaping'),('Hardscaping','Outdoor surface project','hardscaping'),('Maintenance','Garden bed project','bed-maintenance')]
def filters(names):
    return '<div class="filters" role="group" aria-label="Filter by topic" hidden>'+''.join(f'<button type="button" aria-pressed="{str(x=="All").lower()}" data-filter="{x}">{x}</button>' for x in ['All']+names)+'</div>'
def patio_project():
    photos=[('patio-highres-1.jpg',1600,900,'Paver patio framed by retaining walls'),('patio-highres-2.jpg',1067,1600,'Patio and retaining wall beneath string lights'),('patio-highres-3.jpg',1067,1600,'Overhead view of the paver patio'),('patio-highres-4.jpg',1067,1600,'Patio viewed from the surrounding landscape'),('patio-highres-5.jpg',1067,1600,'Entrance to the finished paver patio')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def terraced_wall_project():
    photos=[('terraced-wall-project-1.jpg',1400,933,'Tiered retaining walls on a wooded hillside'),('terraced-wall-project-2.jpg',933,1400,'Terraced stone beds with shrubs'),('terraced-wall-project-3.jpg',933,1400,'Shrubs in a decorative stone bed'),('terraced-wall-project-4.jpg',933,1400,'Close view of a retaining wall and stone plantings')]
    return '<div class="project-gallery">'+''.join('<figure><img src="@assets/photos/'+file+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+alt+'" loading="lazy"></figure>' for file,width,height,alt in photos)+'</div>'
def project_cover(filename,width,height,alt):
    return '<figure class="photo"><img src="@assets/photos/'+filename+'" width="'+str(width)+'" height="'+str(height)+'" alt="'+escape(alt,quote=True)+'" loading="lazy"></figure>'
projects=[
    ('gallery/paver-patio','Paver patio &amp; retaining walls','A paver patio framed by retaining walls and string lights.','patio-highres-1.jpg',1600,900,'Paver patio framed by retaining walls',patio_project),
    ('gallery/terraced-retaining-walls','Terraced retaining walls &amp; plantings','Retaining walls and stone planting beds on a wooded slope.','terraced-wall-project-1.jpg',1400,933,'Tiered retaining walls on a wooded hillside',terraced_wall_project),
]
for path,title,description,filename,width,height,alt,photos in projects:
    cover=project_cover(filename,width,height,alt)
    page(path,title+' | Edwards Landscape Group',description,
        hero('Our work',title,description,'Approved project photo',crumb=crumbs([link('','Home'),link('gallery','Our Work'),title])).replace(plate('Approved project photo'),cover)+
        sec(eye('Project details')+heading('A closer look')+para(description)+photos()+actions(link('gallery','← Back to Our Work','outline'),link('services/hardscaping','Explore hardscaping →')))+quote())
project_cards=[card('Hardscaping',title,description,link(path,'View project →'),project_cover(filename,width,height,alt)).replace('<article ', '<article data-topic="Hardscaping" ') for path,title,description,filename,width,height,alt,_ in projects]
page('gallery','Lynchburg landscape projects | Our Work','Gallery wireframe for approved Lynchburg lawn care, landscaping and hardscaping project photography.',
    hero('Our work',draft('Real projects. Landscapes to enjoy.'),draft('Explore the conditions, choices and finished work behind each project.'),'Gallery cover')+
    sec(eye('Project gallery')+heading('Browse projects')+filters([x[0] for x in gallery])+grid(project_cards+[card(c,draft(t),draft('Town · Project description pending owner approval.'),'<span class="unavailable">'+draft('View project — story pending')+'</span>'+sl(k),plate(t+' image')).replace('<article ',f'<article data-topic="{c}" ') for c,t,k in gallery],'gallery'))+
    sec('<div class="split">'+plate('Featured project')+'<div>'+eye('Featured project')+heading(draft('From first idea to finished landscape.'))+para(draft('Initial challenge, selected services and approved result.'))+link('services','Browse services →')+'</div></div>','soft')+quote())
page('about','About Edwards Landscape Group in Lynchburg, VA','Meet the people behind the Lynchburg landscaping company in this About page wireframe.',
    hero('About Edwards Landscape Group',draft('Local people. Thoughtful landscape care.'),draft('An introduction to Will and the team in Lynchburg, Virginia.'),'Owner portrait')+
    sec(eye('Our story')+heading(draft('Built around care and communication.'))+para(draft('Verified company history, in the owner’s words.'))) +
    sec(eye('The people behind the work')+heading('Meet Will and the team')+grid([card('Owner',draft('Will’s profile'),draft('Approved biography and role.'),media=plate('Owner photo')),card('Team',draft('Meet the crew'),draft('Approved names, roles and team introduction.'),media=plate('Team photo'))],'two'),'soft')+
    sec(eye('What to expect')+heading(draft('From first conversation to follow-up.'))+grid([card('01','Quote',draft('How the team reviews your request.')),card('02','Scheduling &amp; work',draft('How scope, dates and site access are agreed.')),card('03','Follow-up',draft('What happens after the work is complete.'))]))+
    sec(eye('Local work, real feedback')+heading('Customer reviews')+para('A few words from customers who shared their experiences on Google.')+grid([review_card(name,excerpt) for name,excerpt in reviews])+'<div class="actions"><a class="outline" href="'+google_reviews_url+'">See our Google profile ↗</a></div>','soft','reviews')+area()+quote())

articles=[
('blog/summer-to-fall-lawn-care','Summer to Fall Lawn Care: Help Your Lawn Recover','2026-10-05','Seasonal care','aeration-seeding','Turf recovery after summer stress'),
('blog/spring-to-summer-lawn-care','Spring to Summer Lawn Care: A Healthy Transition','2026-05-05','Lawn care','mowing','Preparing the lawn for summer heat'),
('blog/winter-to-spring-lawn-care','From Winter to Spring: Smart Lawn Care for a Strong Start','2026-02-15','Seasonal care','fertilization-weed-control','Assessing turf as growth resumes'),
('blogs/Winter-Lawn-Prep-Blog','Winter Lawn Prep: Fertilization & Overseeding','2025-11-28','Seasonal care','aeration-seeding','Preparing turf for colder conditions')]
topics=['Lawn care','Seasonal care']
articlecards=[]
article_photos=['summer-fall','spring-summer','winter-spring','winter-prep']
for (path,title,date,topic,related,focus),image in zip(articles,article_photos):
    articlecards.append(card(topic,escape(title),f'<time datetime="{date}">{date}</time>',link(path,'Read article: '+escape(title)),photo(image,'Image for '+title)).replace('<article ',f'<article data-topic="{topic}" '))
    content=(ROOT/'content'/(path.split('/')[-1]+'.html')).read_text()
    page(path,title,'Article layout for '+title+' from Edwards Landscape Group in Lynchburg.',
         hero(topic,escape(title),f'<time datetime="{date}">{date}</time>','Article header image',crumb=crumbs([link('','Home'),link('blog','Resources')])).replace(plate('Article header image'),photo(image,'Image for '+title))+
         sec(content+heading('Related service')+sl(related)+para(link('blog','Back to all resources →')))+quote())
page('blog','Lawn Care Tips & Resources for Lynchburg','Browse seasonal lawn care and landscape planning resources for Lynchburg and Central Virginia.',
     hero('Resources','Lawn Care Tips &amp; Resources',draft('Seasonal reading for the lawn, planting beds and outdoor projects ahead.'),'Resources header image')+
     sec(eye('Browse by topic')+heading(draft('Advice for every season.'))+filters(topics)+grid(articlecards))+quote())
def field(id,label,kind='text',auto='',options=None):
    required = id!='referral'
    attrs=f'id="{id}" aria-describedby="{id}-error"'+(' required' if required else '')+(f' autocomplete="{auto}"' if auto else '')
    control=(f'<select {attrs}><option value="">{options[0]}</option>'+''.join('<option>'+escape(x)+'</option>' for x in options[1:])+'</select>') if options else f'<input type="{kind}" {attrs}>'
    return '<div class="field"><label for="'+id+'">'+label+(' *' if required else '')+'</label>'+control+f'<span class="error" id="{id}-error"></span></div>'
def check(s): return '<label class="check"><input type="checkbox"><span>'+s+'</span></label>'
fields=[field('first','First Name',auto='given-name'),field('last','Last Name',auto='family-name'),field('email','Email Address','email','email'),field('phone','Phone Number','tel','tel'),field('address','Address',auto='street-address'),field('budget','Estimated Budget',options=['Select a budget range','$0 - $5k','$5k - $10k','$10k - $25k','$25k - $50k','$50k - $75k','$75k - $100k','$100k+']),field('referral','How did you hear about us?',options=['Select an option','Referral','Google','Word of Mouth','Social Media','Mail'])]
checks=['Aeration and Seeding','Bed Maintenance','Seasonal Cleanup','Fertilization and Weed Control','Drainage','Landscape Design','Hardscaping','Mulching','Tree and Shrub Care','Weekly Mowing','Grading and Land Clearing','New Landscape Installs']
form='<form id="quote-form"><p>Fields marked * are required. This preview does not send or save your information.</p>'+grid(fields,'two')+'<fieldset><legend>Which service(s) are you interested in?</legend>'+grid([check(x) for x in checks],'two')+'</fieldset><div class="field"><label for="message">Message</label><textarea id="message" rows="5"></textarea></div>'+check('I have a hard deadline for this project.')+check('By providing your phone number, you agree to receive text messages from Edwards Landscape Group.')+'<button class="btn" id="review" type="button" hidden>Check quote request</button><noscript>Enable JavaScript to check the form locally. Nothing will be sent.</noscript><p role="status" id="status"></p></form>'
page('contact','Request a landscaping quote in Lynchburg, VA','Preview the Edwards Landscape Group contact form or call the Lynchburg office.',
     sec(eye('Contact Edwards')+'<h1>Request a Quote</h1>'+para(draft('Tell us what you need and where your property is.'))+ '<div class="contact-grid">'+form+'<aside class="note">'+eye('Prefer to call?')+heading('Lynchburg, Virginia')+tel()+para('Monday–Saturday, 8 am–5 pm')+'</aside></div>','soft'))
page('privacy','Privacy policy','Privacy policy review placeholder for Edwards Landscape Group.',
     sec(eye('Edwards Landscape Group')+'<h1>Privacy policy</h1>'+para(draft('Approved policy text to be inserted before launch.'))+link('contact','Contact Edwards')))
