"""Translate public Spanish pages, preserving URLs, code and saved-game keys.
Run collect, fetch (network), then apply. The cache makes builds reproducible.
"""
from pathlib import Path
import json, re, html, sys, time, urllib.parse, urllib.request
from bs4 import BeautifulSoup, Comment, Doctype

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / '_datos/english-cache.json'
QUEUE = ROOT / '_datos/english-queue.json'
cache = json.loads(CACHE.read_text('utf-8')) if CACHE.exists() else {}
cache.update({'Enciclopedia de Tanques': 'PulsaStart · Tank Field Guide', 'Todos los tanques': 'Tank index', 'Carro medio': 'Medium tank', 'Carro pesado': 'Heavy tank', 'Carro ligero': 'Light tank', 'En servicio': 'In service', 'Ficha técnica': 'Specifications', 'Datos técnicos lado a lado': 'Specifications side by side', 'En resumen:': 'Assessment:', 'Tormenta de Acero': 'Tormenta de Acero', 'Retcheno': 'Retcheno'})
strings = set()
def tr(s, apply):
    core = s.strip()
    if not core or not re.search(r'[A-Za-zÁÉÍÓÚáéíóúñÑ]', core): return s
    strings.add(core)
    if not apply: return s
    if core not in cache: raise ValueError('Missing translation: '+core[:100])
    return s[:len(s)-len(s.lstrip())] + cache[core] + s[len(s.rstrip()):]

def walk_json(x, apply, ld=False):
    if isinstance(x, list): return [walk_json(v, apply, ld) for v in x]
    if not isinstance(x, dict): return x
    out = {}
    for k,v in x.items():
        if k == 'ficha': out[k] = {tr(a,apply):tr(b,apply) for a,b in v.items()}
        elif k in ('nombre','nacion','tipo','name','headline','description','operatingSystem') and isinstance(v,str): out[k] = tr(v,apply)
        elif k == 'inLanguage': out[k] = 'en' if apply else v
        else: out[k] = walk_json(v,apply,ld)
    return out

def pages(apply=False):
    for path in ROOT.rglob('*.html'):
        if path.relative_to(ROOT).parts[0]=='es' or any(p.startswith('.') or p.startswith('_') for p in path.relative_to(ROOT).parts): continue
        soup = BeautifulSoup(path.read_text('utf-8'), 'html.parser')
        if not soup.html or soup.html.get('lang') != 'es': continue
        for node in list(soup.find_all(string=True)):
            if isinstance(node,(Comment,Doctype)) or node.parent.name in ('script','style'): continue
            value = tr(str(node),apply)
            if apply: node.replace_with(value)
        for tag in soup.find_all(True):
            for attr in ('alt','title','aria-label','placeholder','data-nacion','data-texto'):
                if tag.has_attr(attr): tag[attr] = tr(tag[attr],apply)
            if tag.name == 'button' and tag.get('data-f') == 'nacion': tag['data-v'] = tr(tag['data-v'],apply)
            if tag.name == 'meta' and (tag.get('name') == 'description' or tag.get('property') in ('og:title','og:description','og:site_name')): tag['content'] = tr(tag['content'],apply)
            if tag.name == 'meta' and tag.get('property') == 'og:locale' and apply: tag['content']='en_GB'
            if tag.name == 'script' and tag.get('type')=='application/ld+json':
                data=walk_json(json.loads(tag.string),apply,True)
                if apply: tag.string=json.dumps(data,ensure_ascii=False)
        if apply:
            soup.html['lang']='en'
            result=str(soup).replace("' tanques'", "' tanks'").replace("' tanque'", "' tank'")
            path.write_text(result.rstrip()+'\n',encoding='utf-8')
    p=ROOT/'herramientas/tanques.json'
    data=walk_json(json.loads(p.read_text('utf-8')),apply)
    if apply: p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')

def request(lines):
    q='\n'.join(lines)
    url='https://translate.googleapis.com/translate_a/single?'+urllib.parse.urlencode({'client':'gtx','sl':'es','tl':'en','dt':'t','q':q})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url,timeout=40) as r: data=json.load(r)
            text=''.join(part[0] or '' for part in data[0])
            translated=text.split('\n')
            if len(translated)!=len(lines):
                if len(lines)==1: return [text]
                half=len(lines)//2
                return request(lines[:half])+request(lines[half:])
            return translated
        except Exception:
            if attempt==3: raise
            time.sleep(2+attempt*2)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='collect':
        pages()
        QUEUE.write_text(json.dumps(sorted(strings),ensure_ascii=False),encoding='utf-8')
        CACHE.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf-8')
        print(len(strings),'unique strings;',sum(map(len,strings)),'characters')
    elif mode=='fetch':
        pending=[s for s in json.loads(QUEUE.read_text('utf-8')) if s not in cache]
        batches=[]; batch=[]; size=0
        for s in pending:
            if size+len(s)>2500 and batch: batches.append(batch); batch=[]; size=0
            batch.append(s); size+=len(s)+1
        if batch: batches.append(batch)
        for i,b in enumerate(batches):
            cache.update(zip(b,request(b)))
            CACHE.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf-8')
            if i%10==0 or i==len(batches)-1: print(i+1,'/',len(batches),'batches',flush=True)
    elif mode=='apply':
        pages(True)
        print('English applied')
