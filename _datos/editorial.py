"""English editorial layer. Run after english.py apply; safe to run repeatedly."""
from pathlib import Path
from bs4 import BeautifulSoup
import json, re
ROOT=Path(__file__).resolve().parent.parent
DATE='2026-11-27'
SITE='https://pulsastart.es'

def write(path,text):
    p=ROOT/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8')

def page(path,title,desc,body,kind='Field notes',script=''):
    template=BeautifulSoup((ROOT/'articulos/glosario/index.html').read_text('utf-8'),'html.parser')
    template.title.string=title+' | PulsaStart'
    template.html['lang']='en'
    template.find('link',rel='canonical')['href']=SITE+'/'+path+'/'
    for tag in template.find_all('meta'):
        key=tag.get('property',tag.get('name'))
        if key in ('description','og:description'): tag['content']=desc
        elif key=='og:title': tag['content']=title+' | PulsaStart'
        elif key=='og:url': tag['content']=SITE+'/'+path+'/'
    for s in template.find_all('script',type='application/ld+json'): s.decompose()
    ld=template.new_tag('script',type='application/ld+json')
    ld.string=json.dumps({'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'inLanguage':'en','datePublished':DATE,'dateModified':DATE,'author':{'@type':'Organization','name':'PulsaStart','url':SITE+'/quienes-somos/'},'mainEntityOfPage':SITE+'/'+path+'/'})
    template.head.append(ld)
    template.main.clear()
    template.main.append(BeautifulSoup(f'<article class="plain wide field-article"><div class="crumbs"><a href="../../">Home</a> / <a href="../../articulos/">Field notes</a></div><span class="kicker">{kind}</span><h1>{title}</h1><p class="lead">{desc}</p><p class="fecha">PulsaStart editorial · Updated <time datetime="{DATE}">27 November 2026</time></p>{body}<aside class="reading-next"><h2>Keep exploring</h2><a href="../../articulos/reading-tank-specifications/">How to read a tank specification</a> · <a href="../../herramientas/armour-lab/">Try the armour geometry lab</a> · <a href="../../articulos/">All field notes</a></aside></article>','html.parser'))
    if script:
        tag=template.new_tag('script',src=script,defer=''); template.body.append(tag)
    write(path+'/index.html',str(template).rstrip()+'\n')

READING='''
<nav class="contents" aria-label="On this page"><b>On this page</b><a href="#variant">Name the variant</a><a href="#protection">Read the armour</a><a href="#mobility">Separate speed from mobility</a><a href="#question">Ask a better question</a></nav>
<h2 id="variant">Start with the small print: which tank?</h2>
<p>A specification table looks precise. The danger is that its rows may describe different vehicles. A family name can cover several guns, engines, turret designs and decades of production. Before comparing two columns, write a one-line identity for each: variant, approximate date, and the role being discussed.</p>
<p>Consider the Sherman. The Tank Museum distinguishes a cast-hull M4A1, the British Firefly conversion and amphibious DD conversions. The Firefly needed internal changes to accommodate its larger gun and ammunition. Those are meaningful differences within one family, not interchangeable entries in a generic “Sherman” column. <a href="https://tankmuseum.org/tank-nuts/tank-collection/m4-sherman">Source: The Tank Museum’s collection notes</a>.</p>
<div class="field-example"><b>A useful comparison question</b><p>“What changed when this vehicle received a different turret?” gives you something to investigate. “Which tank is best?” leaves the date, mission and conditions undefined.</p></div>
<h2 id="protection">Armour thickness is a location, not a score</h2>
<p>A maximum thickness cannot describe the whole vehicle. Ask whether the figure belongs to the hull front, turret front, gun mantlet or another surface. A range is also incomplete unless you know which part uses which value. Comparing one tank’s thickest point with another tank’s main hull plate is not a fair comparison.</p>
<p>Angle introduces another trap: it needs a reference. An angle measured from the vertical is not the same number as an angle measured from the horizontal. In our <a href="../../herramientas/armour-lab/">armour geometry lab</a>, the reference is the plate’s normal: the imaginary line perpendicular to its surface. At zero degrees, the path goes straight through. At sixty degrees, that geometric path is twice the plate’s thickness.</p>
<p>That calculation describes a line through a slab. It does not predict whether a projectile penetrates, breaks up or ricochets. A diagram can clarify a measurement without becoming a combat simulator. Keep that distinction when reading claims about “effective armour”.</p>
<h2 id="mobility">Speed is not a travel timetable</h2>
<p>A quoted top speed answers a narrow question. It does not tell you how long a unit takes to reach a destination, how often it stops, or whether a bridge on the route can carry its vehicles. Even two figures in kilometres per hour may come from different conditions.</p>
<p>Power-to-weight ratio is a helpful calculation: divide engine power by vehicle mass. With consistent units, it lets you ask whether added weight outpaced added power. It does not measure grip, suspension behaviour, gear ratios or mechanical condition. Treat it as one clue, not a replacement for those missing details.</p>
<h2>A production total needs a boundary</h2>
<p>Before using a production figure to explain a campaign, check the years and countries included. A family total that includes post-war manufacture cannot stand for tanks available during a wartime operation. Built, delivered, in service and ready for action describe different quantities.</p>
<p>If two sources disagree, resist the temptation to average them. First ask whether they count the same variants and dates. A rounded estimate with a clear scope is more useful than an exact-looking number with an unknown scope.</p>
<h2 id="question">Use a comparison card, not a winner badge</h2>
<ol><li><b>Identify:</b> exact variant and date.</li><li><b>Define:</b> the job or historical question.</li><li><b>Match:</b> like-for-like measurements and units.</li><li><b>Mark:</b> missing data, estimates and disagreements.</li><li><b>Explain:</b> what the evidence supports and what it does not.</li></ol>
<p>Try this with the <a href="../../herramientas/comparador/">tank comparator</a>. Pick two vehicles and find a row that needs more context. Following that question back to a source is often more revealing than comparing the largest numbers.</p>
<h2>About this guide</h2><p>This is an editorial reading method, not a claim that every historical entry has already been re-audited. The Sherman example is grounded in the museum reference above; the comparison checklist and worked geometry are our own teaching framework.</p>
'''

T34='''
<h2>The name hides two different comparisons</h2>
<p>“T-34 against Panzer IV” is a starting point, not a complete question. Both names cover changing vehicles. Put a date and an armament beside each name before reading the table. Otherwise, a comparison can quietly give one tank an early opponent and the other a later upgrade.</p>
<p>The Tank Museum’s early T-34/76 example is listed with a 76.2 mm L-11 gun and four crew. Its account of the T-34/85 explains that the enlarged turret made room for three men in the turret while introducing a more powerful gun. These are distinct configurations. <a href="https://tankmuseum.org/tank-nuts/tank-collection/t-34-76">Early T-34/76 reference</a>; <a href="https://tankmuseum.org/article/two-new-additions">T-34/85 reference</a>.</p>
<h2>What the turret tells us</h2>
<p>The interesting question is not just how wide the gun barrel became. It is how the work inside the vehicle was organised. A crew count is a compressed description of several tasks: observing, commanding, aiming, loading, driving and communicating. To understand a change, ask which person carried which responsibilities before and after it.</p>
<p>That is also why a gun-and-armour table is incomplete. It may describe the hardware while saying little about how a crew could use it. Do not turn an attractive balance of numbers into a claim that every encounter had a predictable outcome.</p>
<h2>Three questions worth investigating</h2>
<div class="decision-grid"><section><h3>Which year?</h3><p>Compare vehicles that could actually have been present in the same period. Later improvements cannot explain an earlier battle.</p></section><section><h3>Which gun?</h3><p>Record the weapon model, not only its calibre. A shared diameter does not establish equal performance.</p></section><section><h3>Which evidence?</h3><p>Keep museum specifications separate from accounts of a particular action. A vehicle description is not a battle report.</p></section></div>
<h2>Production is a separate question</h2>
<p>The previous version of this comparison treated a broad T-34 family total as if it were a Soviet wartime total. That wording has been removed. Any production comparison needs matching dates, variants and manufacturing countries. The data cards remain useful starting points, but their family totals should not be read as campaign strength.</p>
<h2>Our assessment</h2>
<p>The useful story is how two vehicle families changed under wartime pressures. There is no single, timeless result to attach to their names. For a concrete comparison, choose a year, identify the variants and separate hardware, crew organisation and operational circumstances.</p>
<p><a href="../../tanques/t-34/">Read the T-34 profile</a> · <a href="../../tanques/panzer-iv/">Read the Panzer IV profile</a> · <a href="../../herramientas/comparador/?a=t-34&amp;b=panzer-iv">Open both data cards</a></p>
'''

TIGER='''
<h2>Why we removed the blanket verdict</h2>
<p>An earlier version called the Tiger I the better tank for long-range tank fighting and the IS-2 more useful for breaking fortified defences. That compresses too many unanswered questions into a winner label. A defensible comparison needs a date, vehicle configuration, ammunition, conditions and evidence for the particular claim.</p>
<p>The Tank Museum’s Tiger I record lists an 88 mm main gun, five crew and a mass of 57 tonnes. Its account also discusses reliability problems. These facts establish features and constraints; they do not establish a result against every opposing heavy tank. <a href="https://tankmuseum.org/tank-nuts/tank-collection/tiger-i">Source: The Tank Museum, Tiger I</a>.</p>
<h2>Calibre is a starting measurement</h2>
<div class="tabla-scroll"><table class="specs"><caption>A small comparison with traceable sources</caption><thead><tr><th scope="col">Measurement</th><th scope="col">Tiger I</th><th scope="col">IS-2</th><th scope="col">What it establishes</th></tr></thead><tbody><tr><th scope="row">Listed mass</th><td>57 tonnes</td><td>46 tonnes</td><td>The larger gun did not belong to the heavier vehicle.</td></tr><tr><th scope="row">Crew</th><td>5</td><td>4</td><td>Different crew arrangements; the count alone does not measure workload.</td></tr><tr><th scope="row">Main gun calibre</th><td>88 mm</td><td>122 mm</td><td>Bore diameter, not a shared measure of effectiveness.</td></tr></tbody></table></div>
<p class="sources">Tiger figures: <a href="https://tankmuseum.org/tank-nuts/tank-collection/tiger-i">The Tank Museum</a>. IS-2 figures: <a href="https://tankysmrzovka.cz/wp-content/uploads/2023/06/katalog-exponatu.pdf#page=29">Smržovka armoured-vehicle museum catalogue, page 29</a>. Museum specifications describe their recorded types or exhibits; these rows do not establish identical test conditions.</p>
<p>The pairing contains a useful surprise: the IS-2's listed mass is 11 tonnes lower, despite its larger-calibre gun. That subtraction is straightforward; explaining the design trade-off requires more than the subtraction. A larger weapon does not oblige every other part of a vehicle to grow in the same proportion. The table makes the question visible without pretending to answer it through a score.</p>
<p>The familiar 88 mm versus 122 mm comparison is easy to remember. It is also easy to overinterpret. Calibre measures the bore diameter. It does not, by itself, provide a common test of accuracy, penetration or rate of fire. If a comparison gives those outcomes, look for the ammunition and test conditions behind them.</p>
<p>A more useful table would distinguish observed or documented performance from inference. Where comparable evidence is missing, leave the conclusion open. “Not established here” is more informative than an invented percentage advantage.</p>
<h2>Protection requires a map</h2>
<p>A tank does not have a single armour thickness. The front, side, turret and openings differ. The direction of observation matters, too. Before repeating that one vehicle was “better protected”, ask: where, against what, and according to which evidence?</p>
<p>Our <a href="../../herramientas/armour-lab/">geometry demonstration</a> explains why slope changes the path through a plate. It deliberately does not convert that path into a probability of survival or penetration.</p>
<h2>A better way to read the two profiles</h2>
<ol><li>Write down the variant represented by each specification table.</li><li>Keep any family-wide history separate from that variant’s measurements.</li><li>Look for a documented mission or encounter before discussing performance in action.</li><li>Distinguish mechanical availability from a vehicle’s theoretical performance.</li></ol>
<h2>What this comparison can conclude</h2>
<p>It can identify the questions needed for a serious comparison. It cannot supply a universal winner from a handful of measurements. The profiles below preserve the vehicle data for exploration; claims about direct combat superiority require more specific evidence than this article currently presents.</p>
<p><a href="../../tanques/tiger-i/">Tiger I profile</a> · <a href="../../tanques/is-2/">IS-2 profile</a> · <a href="../../herramientas/comparador/?a=tiger-i&amp;b=is-2">Compare the data cards</a></p>
'''

PHOTOS='''
<h2>A photograph is evidence of one vehicle</h2>
<p>A page may discuss a tank family while showing a later variant, a restored survivor or a museum exhibit. Those are useful images, but the caption needs to tell you what you are looking at. Do not assume that every visible feature belongs to the version described in the specification table.</p>
<p>The Tank Museum’s M4A2E8 “Fury” is a clear example. The museum identifies it as an M4A2E8, while noting that it was dressed as the similar M4A3E8 for the film. The identity of the exhibit and the identity portrayed on screen are different pieces of information. <a href="https://tankmuseum.org/tank-nuts/tank-collection/m4-sherman-fury">Source: the museum’s vehicle record</a>.</p>
<h2>Read the caption in four passes</h2>
<ol><li><b>Subject:</b> which model or variant is shown?</li><li><b>Setting:</b> wartime scene, museum, restoration, demonstration or replica?</li><li><b>Provenance:</b> where is the original image record?</li><li><b>Rights:</b> who made the photograph and under which licence is it used?</li></ol>
<p>These questions serve different purposes. A licence tells you how an image may be reused; it does not prove that its identification is correct. An archive caption can identify the subject without giving you permission to copy the image. Keep attribution and historical interpretation separate.</p>
<h2>The specification beside the photo may describe something else</h2>
<p>On our T-34 page, the photograph shows a T-34-85 while the main data card describes a 76 mm configuration. That distinction belongs beside the image and beside the table, not in a hidden footnote. A reader should not need to recognise a turret shape to notice the mismatch.</p>
<p>Use a visible difference as a question rather than instant proof of an error. A vehicle may have changed during its service or restoration. Check the original record before assigning a date or variant from one feature.</p>
<h2>When a caption is uncertain</h2>
<p>Keep uncertainty visible. “Photographer unknown” is an attribution statement, not a guess about authorship. “Variant not confirmed” is preferable to attaching a confident label merely because it matches the article title. If a photo is illustrative, say so.</p>
<p>For this site, the practical rule is simple: follow the linked Wikimedia Commons record for the image, then follow the historical sources separately. Our illustrations explain ideas; museum and archive photographs document objects and scenes. Neither should be presented as something it is not.</p>
<h2>Try it on a profile</h2>
<p>Open the <a href="../../tanques/t-34/">T-34 profile</a>. Read the image caption before the specification card. Can you identify what is shared between the two variants and what needs a separate reference? That short pause is a useful habit on any military-history website.</p>
'''

LAB='''
<h2>A thicker path is not a penetration prediction</h2>
<p>This original diagram shows one geometric idea: a straight line crosses more material when it meets a flat plate obliquely. Change the thickness and the angle to see the path change. The model is an ideal slab, not a particular tank.</p>
<div class="lab" id="armour-lab"><div class="lab-controls"><label for="plate">Plate thickness <output id="plate-label" for="plate">45 mm</output></label><input id="plate" type="range" min="10" max="150" step="1" value="45"><label for="angle">Angle from the plate normal <output id="angle-label" for="angle">60°</output></label><input id="angle" type="range" min="0" max="75" step="1" value="60"><div class="botones"><button type="button" class="chip" data-angle="0">Straight on</button><button type="button" class="chip" data-angle="45">45°</button><button type="button" class="chip" data-angle="60">60°</button></div><p class="lab-result" aria-live="polite"><output id="path">90.0 mm</output><span>Geometric path through the plate</span></p><p id="multiple">2.00 × the physical thickness</p></div><figure><svg viewBox="0 0 520 330" role="img" aria-labelledby="diagram-title diagram-desc"><title id="diagram-title">Path through an angled plate</title><desc id="diagram-desc">A horizontal line crosses a sloped plate. The highlighted segment is the path inside the material.</desc><defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 10L10 0" stroke="currentColor" opacity=".2"/></pattern></defs><polygon id="slab" fill="url(#hatch)" stroke="currentColor" stroke-width="2" points="205,290 250,290 320,40 275,40"/><path d="M30 165H490" stroke="currentColor" stroke-width="2" stroke-dasharray="7 7"/><path id="inside" d="M215 165H305" stroke="#ba5b23" stroke-width="8"/><path id="normal" d="M260 165L315 70" stroke="currentColor" stroke-width="2"/><text x="25" y="145" fill="currentColor" font-size="15">Straight path →</text><text x="20" y="310" fill="currentColor" font-size="14">Orange: distance inside the plate</text></svg><figcaption>Original schematic. Plate extent is cropped; dimensions use an illustrative scale.</figcaption></figure></div>
<noscript><p class="note">The sliders require JavaScript. The default example is 45 mm at 60°: 45 ÷ cos(60°) = 90 mm. The examples below remain available.</p></noscript>
<h2>The calculation</h2><p><b>Path length = physical thickness ÷ cos(angle).</b> The angle is measured between the path and the plate normal, a line perpendicular to the surface. A zero-degree angle is a straight-on crossing, so the path equals the thickness.</p>
<div class="tabla-scroll"><table class="specs"><caption>Worked examples for a 45 mm ideal plate</caption><thead><tr><th scope="col">Angle from normal</th><th scope="col">Path length</th><th scope="col">Multiplier</th></tr></thead><tbody><tr><td>0°</td><td>45.0 mm</td><td>1.00×</td></tr><tr><td>45°</td><td>63.6 mm</td><td>1.41×</td></tr><tr><td>60°</td><td>90.0 mm</td><td>2.00×</td></tr></tbody></table></div>
<h2>What this teaches — and where it stops</h2><p>Two plates with the same physical thickness can present different geometric paths. That is the lesson. The model contains no material properties, projectile behaviour, velocity, joints or manufacturing details. It cannot answer whether armour will be penetrated, or turn a historical specification into an equivalent thickness against a real weapon.</p><p>The angle is capped at 75° to keep the illustration readable. The formula grows rapidly near 90°, where an ideal line becomes parallel to an infinitely extended plate. That mathematical limit is another reason not to treat this drawing as a model of a complete vehicle.</p>
<h2>Try a prediction first</h2><p>Before moving a slider, predict the result of doubling thickness while keeping the angle fixed. Then test it. Next keep the thickness fixed and change the angle from 30° to 60°. The path will not simply double because the angle has doubled: the relationship uses a cosine, not a straight-line multiplier.</p>
<p>For the broader reading method, see <a href="../../articulos/reading-tank-specifications/">how to read tank specifications</a>. All values here are calculated locally in your browser. No inputs are stored or sent anywhere.</p>
'''

def apply():
    page('articulos/reading-tank-specifications','A tank is more than its spec sheet','A practical method for comparing variants, armour, mobility and production figures without inventing a universal winner.',READING)
    page('articulos/reading-tank-photographs','What a tank photograph can — and cannot — tell you','A field guide to variants, museum exhibits, captions and image provenance.',PHOTOS)
    page('articulos/t-34-contra-panzer-iv','T-34 and Panzer IV: start with the year','How to turn a familiar tank rivalry into a comparison with a defined scope.',T34)
    page('articulos/tiger-i-contra-is-2','Tiger I and IS-2: beyond the winner label','Why calibre and maximum armour thickness cannot settle a historical comparison.',TIGER)
    page('herramientas/armour-lab','The armour geometry lab','Move the plate. Change the angle. See what sloped armour geometry actually means.',LAB,'Interactive field note','../../herramientas/armour-lab.js')
    feature='''<section class="field-feature" aria-labelledby="field-title"><div><span class="kicker">The PulsaStart field guide</span><h2 id="field-title">Understand the machine.<br>Question the numbers.</h2><p>187 vehicle profiles are a starting point. Explore what the specifications leave out, how designs changed, and what a photograph actually shows.</p><a class="field-button" href="articulos/reading-tank-specifications/">Start with the field guide →</a></div><aside><span class="kicker">Try it yourself</span><h3>45 mm can mean a 90 mm path.</h3><p>At 60° from the normal, geometry doubles the path through a plate. Does that make it twice as protective? The distinction matters.</p><a href="herramientas/armour-lab/">Explore the armour lab →</a></aside></section><section class="field-routes" aria-label="Explore by question"><a href="articulos/reading-tank-photographs/"><b>What am I looking at?</b><span>Learn to read a historical photograph.</span></a><a href="articulos/t-34-contra-panzer-iv/"><b>Which version, which year?</b><span>Revisit the T-34 and Panzer IV comparison.</span></a><a href="herramientas/comparador/"><b>Put the evidence side by side.</b><span>Compare data cards, then follow the sources.</span></a></section>'''
    home=BeautifulSoup((ROOT/'index.html').read_text('utf-8'),'html.parser')
    for n in home.select('.field-feature,.field-routes'): n.decompose()
    intro=home.select_one('.intro')
    intro.select_one('h1').string='Tanks, explained.'
    intro.select_one('p').string='An independent guide to armoured vehicles: their history, design choices and the work of the crews behind the specifications.'
    intro.insert_after(BeautifulSoup(feature,'html.parser'))
    home.title.string='PulsaStart | Tanks, explained — history, field notes & interactive tools'
    write('index.html',str(home).rstrip()+'\n')
    # Log the actual release, without inventing a historical publication date.
    for path in ['index.html','novedades/index.html']:
        p=ROOT/path; s=BeautifulSoup(p.read_text('utf-8'),'html.parser')
        log=s.select_one('.novedades')
        if log and not log.find('time',datetime=DATE):
            log.insert(0,BeautifulSoup(f'<li><time datetime="{DATE}">27 November 2026</time><p>English edition: new field guides, the interactive armour geometry lab, revised comparisons and a clearer source policy.</p></li>','html.parser'))
        write(path,str(s).rstrip()+'\n')
    for path in ['articulos/index.html','herramientas/index.html']:
        s=BeautifulSoup((ROOT/path).read_text('utf-8'),'html.parser')
        for n in s.select('.editorial-links'): n.decompose()
        links='''<section class="editorial-links field-routes" aria-label="New field guides"><a href="../articulos/reading-tank-specifications/"><b>Read the specification, not just the numbers</b><span>A practical comparison method.</span></a><a href="../herramientas/armour-lab/"><b>The armour geometry lab</b><span>An original interactive explanation.</span></a><a href="../articulos/reading-tank-photographs/"><b>Read a tank photograph</b><span>Variants, captions and provenance.</span></a></section>'''
        s.select_one('.intro').insert_after(BeautifulSoup(links,'html.parser'))
        write(path,str(s).rstrip()+'\n')
    # Make the re-audit scope honest, rather than claiming every datum is verified.
    p=ROOT/'quienes-somos/index.html'; s=BeautifulSoup(p.read_text('utf-8'),'html.parser')
    article=s.select_one('article'); article.clear()
    article.append(BeautifulSoup('''<span class="kicker">About PulsaStart</span><h1>A small project, with room for better questions.</h1><p>PulsaStart is Retcheno’s independent tank-history project, based in Abarán, Murcia, Spain. It grew out of the documentation work for the game <em>Tormenta de Acero</em>.</p><h2>What you will find here</h2><p>Vehicle profiles give you a starting reference. Field notes explain how to interpret specifications and images. Interactive tools let you explore an idea rather than just read a conclusion.</p><h2>Sources and editorial limits</h2><p>Sources are linked where they support an example or claim. Many older profiles rely on Wikipedia; selected revised pages now include museum references. The collection has not undergone a complete historical re-audit. A translated entry is not automatically a newly verified entry.</p><p>We distinguish a vehicle family from a particular variant where the available material permits it. Missing or uncertain information should remain visible rather than be filled with a confident guess. Our geometry lab is a teaching model, not a ballistic simulator.</p><h2>English edition</h2><p>The English edition was introduced on 27 November 2026. Existing Spanish material was translated with automated assistance; the new field notes and interactive explanations were written for this edition with AI assistance. Technical terminology and historical claims may still need corrections. No museum affiliation, first-hand vehicle testing or expert peer review is implied.</p><h2>Photographs and diagrams</h2><p>Vehicle photographs link to their Wikimedia Commons records and retain the author and licence shown in their captions. Our teaching diagrams are schematic illustrations, not archive photographs.</p><h2>Corrections</h2><p>Found a problem? Email <a href="mailto:tatifray835@gmail.com">tatifray835@gmail.com</a> with the page address, the sentence or figure in question, and a source if you have one. Corrections to a few revised pages should not be read as verification of the entire catalogue.</p>''','html.parser'))
    write('quienes-somos/index.html',str(s).rstrip()+'\n')
    # Explain the photo/table distinction on the existing T-34 record.
    p=ROOT/'tanques/t-34/index.html'; s=BeautifulSoup(p.read_text('utf-8'),'html.parser')
    if not s.select_one('#variant-note'):
        note=BeautifulSoup('''<aside class="note" id="variant-note"><b>Two variants on this page.</b> The photograph shows a T-34-85; the main data card describes a 76 mm configuration, with some family-wide figures. Do not read the image as a visual specification of the table. <a href="../../articulos/reading-tank-photographs/">How to read the photograph</a>.</aside>''','html.parser')
        s.select_one('.prose').insert(0,note)
    write('tanques/t-34/index.html',str(s).rstrip()+'\n')
    # Correct the most misleading assertions in the reviewed T-34 record.
    s=p.read_text('utf-8')
    s=re.sub(r'It was the direct reason[^<]*', 'Its appearance influenced German tank development and up-gunning decisions; those changes should not be reduced to a single cause. ',s)
    p.write_text(s,encoding='utf-8')
    # Do not request advertisements on utility/error/legal screens.
    for path in ['404.html','aviso-legal/index.html','privacidad/index.html']:
        p=ROOT/path; s=BeautifulSoup(p.read_text('utf-8'),'html.parser')
        for tag in s.find_all('script',src=re.compile('adsbygoogle')): tag.decompose()
        write(path,str(s).rstrip()+'\n')
    # Sitemap includes new pages and accurate modification dates for the English release.
    p=ROOT/'sitemap.xml'; s=p.read_text('utf-8')
    for path in ['articulos/reading-tank-specifications/','articulos/reading-tank-photographs/','herramientas/armour-lab/']:
        if SITE+'/'+path not in s: s=s.replace('</urlset>',f'<url><loc>{SITE}/{path}</loc><lastmod>{DATE}</lastmod></url>\n</urlset>')
    s=re.sub(r'<lastmod>.*?</lastmod>',f'<lastmod>{DATE}</lastmod>',s)
    p.write_text(s,encoding='utf-8')
    print('Editorial guides, lab, home and source policy built.')

if __name__=='__main__': apply()
