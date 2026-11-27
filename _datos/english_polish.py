"""Context-aware terminology and consistency pass for the English edition."""
from pathlib import Path
import json,re
from bs4 import BeautifulSoup,Comment,Doctype
ROOT=Path(__file__).resolve().parent.parent
cache=json.loads((ROOT/'_datos/english-cache.json').read_text('utf-8'))
def fix(source,text):
    for a,b in [('Tank Encyclopedia','PulsaStart · Tank Field Guide'),('In a Storm of Steel','In Tormenta de Acero'),('File published on','Profile first published on'),('tokens','profiles'),('Shielding','Armour'),('shielding','armour'),('Autonomy','Range'),('autonomy','range'),('helmet','hull'),('Helmet','Hull'),('Centurion Chariot','Centurion tank'),('Armato P26/40 Trolley','Carro Armato P26/40'),('Armato L6/40 Trolley','Carro Armato L6/40'),('Veloce L3/33 Trolley','Carro Veloce L3/33'),('Veloce L3/33 trolley','Carro Veloce L3/33'),('Veloce L3/33 Car','Carro Veloce L3/33'),('Armato P26/40 Car','Carro Armato P26/40')]: text=text.replace(a,b)
    for a,b in [('heavy truck','heavy tank'),('light truck','light tank'),('cruise car','cruiser tank'),('mid-car','medium tank')]: text=re.sub(a,lambda m:b.capitalize() if m[0][0].isupper() else b,text,flags=re.I)
    if re.search(r'\bcarros?\b',source,re.I):
        text=re.sub(r'(?<!Combat )(?<!combat )\bcars?\b',lambda m:('Tank' if m[0][0].isupper() else 'tank')+('s' if m[0].lower()=='cars' else ''),text)
    if 'CV' in source: text=re.sub(r'\b(?:hp|HP)\b','PS',text)
    text=re.sub(r'\b1 profiles\b','1 profile',text)
    return text
replacements={v:fix(k,v) for k,v in cache.items() if fix(k,v)!=v}
replacements.update({'El acceso es gratuito y no requiere registro.':'Access is free and does not require registration.', 'Own texts; The photographs come from Wikimedia Commons and retain the license and author indicated on each file.':'Photographs are credited in each profile, with links to their original records and licences.'})
def correct(s):
    core=s.strip()
    if core in replacements: s=s.replace(core,replacements[core])
    for a,b in [('Interwars','Interwar years'),('cavalry chariot','cavalry tank'),('improvised cart','improvised tank'),('improvised wagon','improvised tank'),('cruise ship','cruiser tank'),('cruising chariot','cruiser tank'),('assault cannon','assault gun'),('Semovente gives','Semovente da'),('Armato M11/39 Tank','Carro Armato M11/39'),('Armato M13/40 Carriage','Carro Armato M13/40'),('Ferdinand / Elephant','Ferdinand / Elefant')]:s=s.replace(a,b)
    if s.strip() in ('china','ram','nashorn','wespe'):s=s.replace(s.strip(),s.strip().capitalize())
    s=s.replace('El acceso es gratuito y no requiere registro.','Access is free and does not require registration.')
    return s
def apply():
    for p in ROOT.rglob('*.html'):
        if p.relative_to(ROOT).parts[0]=='es' or any(x.startswith(('_','.')) for x in p.relative_to(ROOT).parts):continue
        soup=BeautifulSoup(p.read_text('utf-8'),'html.parser')
        if not soup.html:continue
        for n in list(soup.find_all(string=True)):
            if isinstance(n,(Comment,Doctype)) or n.parent.name in ('script','style'):continue
            n.replace_with(correct(str(n)))
        for tag in soup.find_all(True):
            for a in ('alt','title','aria-label','placeholder','data-texto','data-nacion','data-v'):
                if a in tag.attrs: tag[a]=correct(tag[a])
            if tag.name=='meta' and 'content' in tag.attrs:tag['content']=correct(tag['content'])
        # Rebuild the search text from what readers actually see.
        for card in soup.select('[data-texto]'):
            card['data-texto']=card.get_text(' ',strip=True).lower()
        for tag in soup.select('.site-foot p'):
            tag.string='PulsaStart · Tank Field Guide. Photographs are credited in each profile with their author, licence and source.'
        for tag in soup.find_all('script',type='application/ld+json'):
            def metadata(x):
                if isinstance(x,str):return correct(x)
                if isinstance(x,list):return [metadata(v) for v in x]
                if isinstance(x,dict):return {k:metadata(v) for k,v in x.items()}
                return x
            tag.string=json.dumps(metadata(json.loads(tag.string)),ensure_ascii=False)
        # Headings should preserve the game's proper name.
        for tag in soup.find_all('h2'):
            if tag.get_text(strip=True)=='In a Storm of Steel':tag.string='In Tormenta de Acero'
        if p.relative_to(ROOT).as_posix()=='privacidad/index.html':
            for paragraph in soup.find_all('p'):
                text=paragraph.get_text(' ',strip=True)
                if text.startswith('You can order at any time'):
                    paragraph.clear()
                    paragraph.append(BeautifulSoup('You can request access to, rectification or erasure of your data, restriction of processing, object to processing, and request data portability by writing to <a href="mailto:tatifray835@gmail.com">tatifray835@gmail.com</a>.','html.parser'))
        # Update internal labels for the rewritten comparisons.
        titles={'t-34-contra-panzer-iv':'T-34 and Panzer IV: start with the year','tiger-i-contra-is-2':'Tiger I and IS-2: beyond the winner label'}
        for a in soup.find_all('a',href=True):
            for slug,title in titles.items():
                if a['href'].rstrip('/').endswith(slug) and not a.find('img'):
                    a.string=title
        p.write_text(str(soup).rstrip()+'\n',encoding='utf-8')
    p=ROOT/'herramientas/tanques.json'
    def walk(x):
        if isinstance(x,str):return correct(x)
        if isinstance(x,list):return [walk(v) for v in x]
        if isinstance(x,dict):return {correct(k):(v.lower() if k in ('slug','clave') else walk(v)) for k,v in x.items()}
        return x
    p.write_text(json.dumps(walk(json.loads(p.read_text('utf-8'))),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print('Terminology, search index and profile labels corrected.')
if __name__=='__main__':apply()
