"""Static release checks: links, language, structured data and filter consistency."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
import json,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
errors=[]; count=0
for p in ROOT.rglob('*.html'):
    if any(x.startswith(('_','.')) for x in p.relative_to(ROOT).parts):continue
    s=BeautifulSoup(p.read_text('utf-8'),'html.parser')
    if not s.html:continue
    count+=1
    expected='es' if p.relative_to(ROOT).parts[0]=='es' else 'en'
    if s.html.get('lang')!=expected:errors.append(f'Language: {p.relative_to(ROOT)}')
    if (ROOT/'es/index.html').exists():
        if len(s.select('#site-language'))!=1:errors.append(f'Language control: {p.relative_to(ROOT)}')
        if {t.get('hreflang') for t in s.select('link[hreflang]')}!={'en','es','x-default'}:errors.append(f'Alternate languages: {p.relative_to(ROOT)}')
    if len(s.find_all('h1'))!=1:errors.append(f'H1: {p.relative_to(ROOT)}')
    for tag in s.find_all('script',type='application/ld+json'):
        try:json.loads(tag.string)
        except Exception as e:errors.append(f'JSON-LD: {p}: {e}')
    ids=[t['id'] for t in s.find_all(id=True)]
    if len(ids)!=len(set(ids)):errors.append(f'Duplicate IDs: {p.relative_to(ROOT)}')
    for t in s.find_all(['a','img','script','link']):
        value=t.get('href',t.get('src','')); u=urlsplit(value)
        if not value or u.scheme or u.netloc:continue
        q=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (p.parent/unquote(u.path))
        if not u.path:q=p
        if q.is_dir():q=q/'index.html'
        if not q.exists():errors.append(f'Missing: {p.relative_to(ROOT)} -> {value}')
        elif u.fragment and q.suffix=='.html':
            target=s if q.resolve()==p.resolve() else BeautifulSoup(q.read_text('utf-8'),'html.parser')
            if not target.find(id=unquote(u.fragment)):errors.append(f'Anchor: {p.relative_to(ROOT)} -> {value}')
home=BeautifulSoup((ROOT/'index.html').read_text('utf-8'),'html.parser')
countries={t['data-v'] for t in home.select('[data-f="nacion"]')}
for card in home.select('[data-nacion]'):
    if card['data-nacion'] not in countries:errors.append('Country filter mismatch: '+card['data-nacion'])
    if card['data-texto']!=card['data-texto'].lower():errors.append('Search case mismatch')
ET.parse(ROOT/'sitemap.xml')
data=json.loads((ROOT/'herramientas/tanques.json').read_text('utf-8'))
original=json.loads((ROOT/'_datos/tanques.json').read_text('utf-8'))
if {t['slug'] for t in data['tanques']}!={t['slug'] for t in original}:errors.append('Vehicle identifiers changed during translation')
for t in data['tanques']:
    if not (ROOT/'tanques'/t['slug']/'index.html').exists():errors.append('Missing tool profile '+t['slug'])
if (ROOT/'es/index.html').exists():
    spanish=json.loads((ROOT/'es/herramientas/tanques.json').read_text('utf-8'))
    if {t['slug'] for t in spanish['tanques']}!={t['slug'] for t in original}:errors.append('Spanish tool identifiers changed')
    eshome=BeautifulSoup((ROOT/'es/index.html').read_text('utf-8'),'html.parser')
    escountries={t['data-v'] for t in eshome.select('[data-f="nacion"]')}
    for card in eshome.select('[data-nacion]'):
        if card['data-nacion'] not in escountries:errors.append('Spanish country filter mismatch: '+card['data-nacion'])
print(f'{count} HTML pages checked; {len(errors)} errors.')
for e in errors[:50]:print(e)
sys.exit(bool(errors))
