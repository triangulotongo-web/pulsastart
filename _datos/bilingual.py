"""Build a Spanish mirror of the current English edition and language controls.
Usage: python _datos/bilingual.py [--fetch]
Normal builds are offline; --fetch translates only missing public strings.
"""
from pathlib import Path
from bs4 import BeautifulSoup, Comment, Doctype
from urllib.parse import urljoin, urlsplit, urlencode
import json, re, sys, time, urllib.request
import english_polish

ROOT=Path(__file__).resolve().parent.parent
SITE='https://pulsastart.es'
FILE=ROOT/'_datos/spanish-cache.json'
cache=json.loads(FILE.read_text('utf-8')) if FILE.exists() else {}
original=json.loads((ROOT/'_datos/english-cache.json').read_text('utf-8'))
for es,en in original.items():
    cache.setdefault(en,es)
    cache.setdefault(english_polish.correct(en),es)
cache.update({'PulsaStart · Tank Field Guide':'PulsaStart · Guía de tanques','Tanks, explained.':'Entiende los tanques.','Tank index':'Catálogo de tanques','Interwar years':'Entreguerras','Field notes':'Guías','Armour':'Blindaje','Range':'Autonomía','Specifications':'Ficha técnica','Tormenta de Acero':'Tormenta de Acero','PulsaStart':'PulsaStart','Retcheno':'Retcheno','Read the specification, not just the numbers':'Aprende a interpretar una ficha técnica','The armour geometry lab':'El laboratorio de geometría del blindaje','Straight on':'De frente','Plate thickness':'Grosor de la placa','Angle from the plate normal':'Ángulo respecto a la normal de la placa','Geometric path through the plate':'Recorrido geométrico dentro de la placa','2.00 × the physical thickness':'2,00 × el grosor físico','Tank':'Tanque','Home':'Inicio'})
needed=set()
def tr(value,apply):
    core=value.strip()
    if not core or not re.search(r'[A-Za-zÀ-ÿ]',core):return value
    needed.add(core)
    if not apply:return value
    if core not in cache:raise ValueError('Missing Spanish: '+core[:90])
    translated=cache[core].replace('PulsaInicio','PulsaStart').replace('laboratorio de armaduras','laboratorio de blindaje').replace('geometría de armaduras','geometría del blindaje').replace('dentro del plato','dentro de la placa')
    translated=re.sub(r'\b1 fichas\b','1 ficha',translated)
    return value[:len(value)-len(value.lstrip())]+translated+value[len(value.rstrip()):]

def data(x,apply,key=''):
    if isinstance(x,list):return [data(v,apply) for v in x]
    if not isinstance(x,dict):return x
    result={}
    for k,v in x.items():
        if k=='ficha':result[k]={tr(a,apply):tr(b,apply) for a,b in v.items()}
        elif k in ('nombre','nacion','tipo','name','headline','description','operatingSystem') and isinstance(v,str):result[k]=tr(v,apply)
        elif k=='inLanguage':result[k]='es' if apply else v
        elif k in ('url','mainEntityOfPage') and isinstance(v,str) and v.startswith(SITE):result[k]=v.replace(SITE+'/',SITE+'/es/',1) if apply else v
        else:result[k]=data(v,apply,k)
    return result

def path_url(p):return '/'+p.relative_to(ROOT).as_posix().removesuffix('index.html')

def controls(s,url,language):
    for tag in s.select('[data-language-ui],script[src="/language.js"],link[hreflang]'):tag.decompose()
    esurl='/es'+url
    for lang,href in [('en',url),('es',esurl),('x-default',url)]:
        link=s.new_tag('link',rel='alternate',hreflang=lang,href=SITE+href);s.head.append(link)
    script=s.new_tag('script',src='/language.js',defer='');s.head.append(script)
    es=language=='es'
    label='Idioma' if es else 'Language'
    auto='Automático (navegador)' if es else 'Automatic (browser)'
    ui=f'''<div class="language-control" data-language-ui><label for="site-language">{label}</label><select id="site-language" aria-label="{label}"><option value="auto">{auto}</option><option value="es">Español</option><option value="en">English</option></select><noscript><a href="{esurl}" lang="es">Español</a> · <a href="{url}" lang="en">English</a></noscript></div>'''
    s.select_one('.site-head .brand').insert_after(BeautifulSoup(ui,'html.parser'))
    if url=='/privacidad/':
        for node in s.select('[data-language-policy]'):node.decompose()
        policy=('El selector de idioma guarda tu preferencia en el almacenamiento local del navegador (pulsastart.language). En modo Automático se utiliza el idioma que comunica el navegador. La detección se realiza en tu navegador; puedes borrar la preferencia al eliminar los datos de este sitio.' if es else 'The language selector saves your preference in browser local storage (pulsastart.language). Automatic mode uses the language reported by your browser. Detection runs in your browser; you can remove the preference by clearing this site’s stored data.')
        s.select_one('main article').append(BeautifulSoup('<p data-language-policy>'+policy+'</p>','html.parser'))

def render(p,apply):
    soup=BeautifulSoup(p.read_text('utf-8'),'html.parser')
    if not soup.html:return
    url=path_url(p)
    # Existing controls are generated, not translated content.
    for tag in soup.select('[data-language-ui],[data-language-policy],script[src="/language.js"],link[hreflang]'):tag.decompose()
    for node in list(soup.find_all(string=True)):
        if isinstance(node,(Comment,Doctype)) or node.parent.name in ('script','style'):continue
        value=tr(str(node),apply)
        if apply:node.replace_with(value)
    for tag in soup.find_all(True):
        for attr in ('alt','title','aria-label','placeholder','data-nacion'):
            if tag.has_attr(attr):tag[attr]=tr(tag[attr],apply)
        if tag.name=='button' and tag.get('data-f')=='nacion':tag['data-v']=tr(tag['data-v'],apply)
        if tag.name=='meta' and (tag.get('name')=='description' or tag.get('property') in ('og:title','og:description','og:site_name')):tag['content']=tr(tag['content'],apply)
        if tag.name=='script' and tag.get('type')=='application/ld+json':
            value=data(json.loads(tag.string),apply)
            if apply:tag.string=json.dumps(value,ensure_ascii=False)
    if not apply:return
    soup.html['lang']='es'
    for tag in soup.find_all(True):
        if tag.name=='meta' and tag.get('property')=='og:locale':tag['content']='es_ES'
        if tag.name=='meta' and tag.get('property')=='og:url':tag['content']=SITE+'/es'+url
        for attr in ('href','src'):
            value=tag.get(attr)
            if not value or value.startswith(('#','mailto:','data:')):continue
            u=urlsplit(urljoin(SITE+url,value))
            if u.netloc!='pulsastart.es':continue
            target=u.path
            if target.startswith('/es/'):target=target[3:]
            # Content pages mirror; common media and CSS retain a single URL.
            content=target.endswith('/') or target.endswith('.html')
            local_script=target in ('/herramientas/comparador.js','/herramientas/adivina.js','/herramientas/armour-lab.js')
            dest=('/es'+target) if content or local_script else target
            if u.query:dest+='?'+u.query
            if u.fragment:dest+='#'+u.fragment
            tag[attr]=(SITE+dest) if tag.name=='link' and 'canonical' in tag.get('rel',[]) else dest
    for card in soup.select('[data-texto]'):card['data-texto']=card.get_text(' ',strip=True).lower()
    controls(soup,url,'es')
    text=str(soup).replace("' tank'","' tanque'").replace("' tanks'","' tanques'")
    target=ROOT/'es'/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text.rstrip()+'\n',encoding='utf-8')
    english=BeautifulSoup(p.read_text('utf-8'),'html.parser');controls(english,url,'en');p.write_text(str(english).rstrip()+'\n',encoding='utf-8')

def fetch(lines):
    url='https://translate.googleapis.com/translate_a/single?'+urlencode({'client':'gtx','sl':'en','tl':'es','dt':'t','q':'\n'.join(lines)})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url,timeout=40) as r:answer=json.load(r)
            text=''.join(x[0] or '' for x in answer[0]);parts=text.split('\n')
            if len(parts)==len(lines):return parts
            if len(lines)==1:return [text]
            half=len(lines)//2;return fetch(lines[:half])+fetch(lines[half:])
        except Exception:
            if attempt==3:raise
            time.sleep(attempt+1)

def main():
    pages=[p for p in ROOT.rglob('*.html') if p.relative_to(ROOT).parts[0]!='es' and not any(x.startswith(('_','.')) for x in p.relative_to(ROOT).parts)]
    for p in pages:render(p,False)
    source=json.loads((ROOT/'herramientas/tanques.json').read_text('utf-8'));data(source,False)
    missing=sorted(needed-cache.keys())
    print(len(missing),'new Spanish strings;',sum(map(len,missing)),'characters',flush=True)
    if missing and '--fetch' not in sys.argv:raise ValueError('Run bilingual.py --fetch to prepare missing translations.')
    batch=[];batches=[];size=0
    for s in missing:
        if size+len(s)>2400 and batch:batches.append(batch);batch=[];size=0
        batch.append(s);size+=len(s)+1
    if batch:batches.append(batch)
    for i,b in enumerate(batches):
        cache.update(zip(b,fetch(b)));FILE.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf-8')
        if i%10==0:print(i+1,'/',len(batches),'batches',flush=True)
    FILE.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf-8')
    for p in pages:render(p,True)
    tools=ROOT/'es/herramientas';tools.mkdir(parents=True,exist_ok=True)
    (tools/'tanques.json').write_text(json.dumps(data(source,True),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    # Restore the original Spanish runtime strings; identifiers and storage stay identical.
    import subprocess
    for name in ('comparador.js','adivina.js'):
        js=subprocess.check_output(['git','show','67a96a885a9c9bbeac396464d688cf89f9217604:herramientas/'+name],cwd=ROOT).decode('utf-8')
        (tools/name).write_text(js.replace('../../img/','/img/'),encoding='utf-8')
    js=(ROOT/'herramientas/armour-lab.js').read_text('utf-8')
    js=js.replace(' × the physical thickness',' × el grosor físico').replace('A ${t} mm plate at ${degrees} degrees from its normal gives a geometric crossing of ${distance.toFixed(1)} mm. This is not a penetration model.','Una placa de ${t} mm a ${degrees} grados respecto a su normal tiene un recorrido geométrico de ${distance.toFixed(1)} mm. No es un modelo de penetración.')
    (tools/'armour-lab.js').write_text(js,encoding='utf-8')
    # Alternate URLs are discoverable without relying on JavaScript.
    import xml.etree.ElementTree as ET
    p=ROOT/'sitemap.xml';tree=ET.parse(p);ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    for item in list(tree.getroot()):
        loc=item.find(ns+'loc')
        if loc is not None and loc.text.startswith(SITE+'/es/'):tree.getroot().remove(item)
    for item in list(tree.getroot()):
        import copy
        duplicate=copy.deepcopy(item);duplicate.find(ns+'loc').text=duplicate.find(ns+'loc').text.replace(SITE+'/',SITE+'/es/',1);tree.getroot().append(duplicate)
    ET.register_namespace('',ns[1:-1]);tree.write(p,encoding='utf-8',xml_declaration=True)
    print('Spanish mirror and language controls built.',flush=True)

if __name__=='__main__':main()
