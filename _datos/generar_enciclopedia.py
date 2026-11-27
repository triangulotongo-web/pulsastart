# Genera la Enciclopedia de Tanques: portada, fichas, páginas por época, acerca de, 404 y sitemap.
# Uso: python _datos/generar_enciclopedia.py   (desde la carpeta pulsastart)
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATOS = Path(__file__).resolve().parent
HOY = "2026-11-12"
SITIO = "https://pulsastart.es"
TANQUES = json.loads((DATOS / "tanques.json").read_text(encoding="utf-8"))
FOTOS = json.loads((DATOS / "fotos.json").read_text(encoding="utf-8"))
import re
import importlib.util
_spec = importlib.util.spec_from_file_location("articulos", DATOS / "articulos.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
VER = {}
for _c in A.COMPARATIVAS:
    for _s in (_c["a"], _c["b"]):
        VER.setdefault(_s, []).append((f'articulos/{_c["slug"]}/', _c["titulo"]))
for _l in A.LISTAS:
    for _i in _l["items"]:
        VER.setdefault(_i[0], []).append((f'articulos/{_l["slug"]}/', _l["titulo"]))
for _h in A.HISTORIA + A.BATALLAS:
    _men = []
    for _t, _ps in _h["secciones"]:
        for _p in _ps:
            _men += re.findall(r"\{([a-z0-9-]+)\}", _p)
    for _s in dict.fromkeys(_men):
        VER.setdefault(_s, []).append((f'articulos/{_h["slug"]}/', _h["titulo"]))


# fecha en que se publicó cada ficha, según la tanda en la que entró
_FECHA_TANDA = {**{k: "2026-11-12" for k in "abcdefghi"}, **{k: "2026-11-13" for k in "jkl"}}
FECHA = {}
for _f in sorted(DATOS.glob("tanques_*.json")):
    _letra = _f.stem.split("_")[1]
    for _t in json.loads(_f.read_text(encoding="utf-8")):
        FECHA[_t["slug"]] = _FECHA_TANDA.get(_letra, "2026-11-15")
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_larga(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


NOVEDADES = json.loads((DATOS / "novedades.json").read_text(encoding="utf-8"))


def alt_txt(t):
    return f'Fotografía del {t["nombre"]}, {t["tipo"][0].lower() + t["tipo"][1:]} {PAISES[t["nacion"]][1]} {t["nacion"]} ({t["anio"]})'


EPOCAS = [
    ("gm1", "primera-guerra-mundial", "Primera Guerra Mundial", "1916–1918", "Los primeros carros de combate nacen para romper el punto muerto de las trincheras."),
    ("ew", "entreguerras", "Entreguerras", "1919–1939", "Veinte años de experimentos: tanques ligeros, doctrinas nuevas y la Guerra Civil española como campo de pruebas."),
    ("gm2", "segunda-guerra-mundial", "Segunda Guerra Mundial", "1939–1945", "El carro de combate se convierte en el arma decisiva de la guerra terrestre."),
    ("gf", "guerra-fria", "Guerra Fría", "1946–1991", "El carro de combate principal: más potencia de fuego, blindaje compuesto y electrónica."),
]
EP = {e[0]: e for e in EPOCAS}
PAISES = {
    "Alemania": ("alemania", "de", "Del A7V de 1918 a los Leopard: Alemania marcó la doctrina acorazada de la Segunda Guerra Mundial y volvió a fabricar carros propios en los años sesenta."),
    "Argentina": ("argentina", "de", "Argentina encargó en los años setenta un carro medio adaptado a sus puentes y carreteras, y lo fabricó en el país."),
    "Austria": ("austria", "de", "Austria, neutral y montañosa, optó por un carro ligero con un cañón grande en lugar de carros pesados."),
    "China": ("china", "de", "China comenzó fabricando bajo licencia el T-54 soviético y desarrolló a partir de él su propia familia de carros."),
    "Estados Unidos": ("estados-unidos", "de", "La industria estadounidense produjo carros en cantidades enormes durante la Segunda Guerra Mundial y equipó a medio mundo durante la Guerra Fría."),
    "Francia": ("francia", "de", "Francia inventó la torreta giratoria con el Renault FT, tenía algunos de los carros mejor blindados de 1940 y apostó por la ligereza en la posguerra."),
    "Israel": ("israel", "de", "Israel empezó modernizando carros de segunda mano de otros países y terminó diseñando el suyo propio, el Merkava."),
    "Japón": ("japon", "de", "Japón dio prioridad a la marina y a la aviación; sus carros, pensados para China y el Pacífico, eran ligeros."),
    "Reino Unido": ("reino-unido", "del", "El Reino Unido inventó el carro de combate en 1916 y, tras años de dividir sus diseños entre carros de crucero y de infantería, creó con el Centurion uno de los grandes carros de la posguerra."),
    "Corea del Sur": ("corea-del-sur", "de", "Corea del Sur pasó de depender de carros estadounidenses a diseñar y fabricar los suyos en los años ochenta."),
    "Sudáfrica": ("sudafrica", "de", "Aislada por el embargo internacional, Sudáfrica reconstruyó durante décadas sus carros Centurion hasta convertirlos en el Olifant."),
    "Suiza": ("suiza", "de", "Suiza diseñó en los años sesenta carros propios, estrechos y compactos, pensados para un país de montaña."),
    "Rumanía": ("rumania", "de", "Rumanía desarrolló sus propios carros a partir del T-55 para depender menos de la Unión Soviética."),
    "Suecia": ("suecia", "de", "Suecia, neutral, desarrolló carros propios muy originales, pensados para defender su territorio."),
    "Unión Soviética": ("union-sovietica", "de la", "La Unión Soviética fabricó más carros que ningún otro país: sencillos, bajos y producidos en grandes series."),
}
PAISES["España"] = ("espana", "de", "España diseñó durante la Guerra Civil un carro ligero propio, el Verdeja, que no llegó a fabricarse; después se equipó con carros estadounidenses, franceses y alemanes, algunos construidos en Sevilla.")
PAISES["Rusia"] = ("rusia", "de", "La Rusia imperial ensayó durante la Primera Guerra Mundial vehículos de asalto muy poco convencionales.")
PAISES["Australia"] = ("australia", "de", "Australia diseñó y fabricó durante la Segunda Guerra Mundial su único carro propio, ante el temor de una invasión japonesa.")
PAISES["Canadá"] = ("canada", "de", "Canadá fabricó carros para el Imperio británico durante la Segunda Guerra Mundial, incluido un diseño propio, el Ram.")
PAISES["Nueva Zelanda"] = ("nueva-zelanda", "de", "Nueva Zelanda, sin carros al comienzo de la Segunda Guerra Mundial, improvisó un vehículo blindado sobre un tractor.")
PAISES["Brasil"] = ("brasil", "de", "Brasil tuvo en los años ochenta una industria de blindados muy exportadora, que llegó a diseñar un carro de combate principal propio.")
PAISES["Checoslovaquia"] = ("checoslovaquia", "de", "La industria checoslovaca fabricaba antes de 1939 algunos de los mejores carros ligeros de Europa, que Alemania aprovechó tras ocupar el país.")
PAISES["Hungría"] = ("hungria", "de", "Hungría, aliada de Alemania, fabricó sus propios carros a partir de licencias suecas y checoslovacas.")
PAISES["Italia"] = ("italia", "de", "Italia entró en la guerra con carros ligeros y medios pensados para la montaña, que resultaron insuficientes en el desierto.")
PAISES["Polonia"] = ("polonia", "de", "Polonia desarrolló en los años treinta un carro ligero moderno, pero solo pudo fabricar unos pocos antes de 1939.")
PAISES["Yugoslavia"] = ("yugoslavia", "de", "Yugoslavia fabricó bajo licencia una versión mejorada del T-72, con piezas de todas sus repúblicas.")
e = html.escape


def head(title, desc, path, depth, extra=""):
    pre = "../" * depth
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITIO}/{path}">
<meta name="theme-color" content="#46552f">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Enciclopedia de Tanques">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITIO}/{path}">
{extra}<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' fill='%2346552f'/><path d='M10 40h44v8H10zM18 30h24v10H18zM42 33h16v3H42z' fill='white'/></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}estilo.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2735545643042840" crossorigin="anonymous"></script>
</head>
<body>
'''


def cabecera(depth, actual=""):
    pre = "../" * depth or "./"
    def a(href, txt, key):
        cur = ' aria-current="page"' if key == actual else ""
        return f'<a href="{pre}{href}"{cur}>{txt}</a>'
    return f'''<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{pre}"><b>Enciclopedia de Tanques</b><small>pulsastart.es</small></a>
    <nav class="site-nav" aria-label="Secciones">
      {a("", "Todos los tanques", "inicio")}
      {a("epoca/primera-guerra-mundial/", "1916–1918", "gm1")}
      {a("epoca/entreguerras/", "Entreguerras", "ew")}
      {a("epoca/segunda-guerra-mundial/", "1939–1945", "gm2")}
      {a("epoca/guerra-fria/", "Guerra Fría", "gf")}
      {a("pais/", "Por país", "pais")}
      {a("prototipos/", "Prototipos", "proto")}
      {a("articulos/", "Artículos", "art")}
      {a("herramientas/", "Comparador y juego", "herr")}
      {a("quienes-somos/", "Acerca de", "acerca")}
    </nav>
  </div>
</header>
'''


def pie(depth):
    pre = "../" * depth or "./"
    return f'''<footer class="site-foot">
  <div class="wrap">
    <p>Enciclopedia de Tanques. Textos propios; las fotografías proceden de Wikimedia Commons y conservan la licencia y el autor indicados en cada ficha.</p>
    <nav aria-label="Información">
      <a href="{pre}novedades/">Novedades</a>
      <a href="{pre}quienes-somos/">Acerca de</a>
      <a href="{pre}aviso-legal/">Aviso legal</a>
      <a href="{pre}privacidad/">Privacidad y cookies</a>
      <a href="mailto:tatifray835@gmail.com">Contacto</a>
    </nav>
  </div>
</footer>

</body>
</html>
'''


def tarjeta(t, depth, h="h2"):
    pre = "../" * depth
    f = FOTOS[t["slug"]]
    return f'''      <li class="entry" data-epoca="{t["epoca"]}" data-proto="{1 if t.get("prototipo") else 0}" data-nacion="{e(t["nacion"])}" data-texto="{e((t["nombre"] + " " + t["nacion"] + " " + t["tipo"]).lower())}">
        <a href="{pre}tanques/{t["slug"]}/">
          <img src="{pre}img/{t["slug"]}.jpg" alt="{e(alt_txt(t))}" width="{f["w"]}" height="{f["h"]}" loading="lazy">
          <div class="entry-body">
            <span class="kicker">{e(t["nacion"])} · {t["anio"]}</span>
            <{h}>{e(t["nombre"])}</{h}>
            <p>{e(t["tipo"])}</p>
          </div>
        </a>
      </li>
'''


def escribir(rel, contenido):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    for intento in range(10):  # en Windows el archivo puede estar bloqueado un momento (antivirus, servidor de pruebas)
        try:
            p.write_text(contenido, encoding="utf-8", newline="\n")
            return
        except OSError:
            if intento == 9:
                raise
            import time
            time.sleep(0.5)


orden = sorted(TANQUES, key=lambda t: (t["anio"], t["nombre"]))
naciones = sorted({t["nacion"] for t in TANQUES})

# ---------------------------------------------------------------- portada
PORTADA_ART = "".join(f'    <li><a href="articulos/{h["slug"]}/">{e(h["titulo"])}</a><p>{e(h["resumen"].split(", ")[0])}.</p></li>\n' for h in A.HISTORIA)
PORTADA_ART += "".join(f'    <li><a href="articulos/{c["slug"]}/">{e(c["titulo"].split(": ")[0])}</a><p>{e(c["titulo"].split(": ", 1)[1])}</p></li>\n' for c in A.COMPARATIVAS[:4])
PORTADA_ART += "".join(f'    <li><a href="articulos/{l["slug"]}/">{e(l["titulo"])}</a><p>{e(l["intro"].split(". ")[0])}.</p></li>\n' for l in A.LISTAS[:3])
PORTADA_ART += '    <li><a href="articulos/glosario/">Glosario</a><p>Los términos técnicos explicados de forma sencilla.</p></li>\n    <li><a href="articulos/cronologia/">Cronología</a><p>Todos los tanques ordenados por año.</p></li>\n'

chips_e = "".join(f'<button type="button" class="chip" data-f="epoca" data-v="{k}" aria-pressed="false">{n}</button>' for k, _, n, _, _ in EPOCAS)
chips_n = "".join(f'<button type="button" class="chip" data-f="nacion" data-v="{e(n)}" aria-pressed="false">{e(n)}</button>' for n in naciones)
ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "Enciclopedia de Tanques", "url": SITIO + "/", "inLanguage": "es"}, ensure_ascii=False)
portada = head("Enciclopedia de Tanques: historia y datos técnicos de los carros de combate",
               f"Fichas de {len(TANQUES)} carros de combate desde 1916 hasta la Guerra Fría: historia, diseño, datos técnicos y fotografías reales. En español.",
               "", 0, f'<script type="application/ld+json">{ld}</script>\n') + cabecera(0, "inicio") + f'''
<main class="wrap">
  <section class="intro">
    <span class="kicker">Carros de combate · 1916–1991</span>
    <h1>Enciclopedia de Tanques</h1>
    <p>Historia, diseño y datos técnicos de {len(TANQUES)} carros de combate, del Mark IV de 1917 al M1 Abrams. Cada ficha incluye una fotografía real y las fuentes consultadas.</p>
  </section>

  <section aria-label="Buscar y filtrar" class="tools">
    <div>
      <label for="q">Buscar</label>
      <input class="search" id="q" type="search" placeholder="Nombre, país o tipo" autocomplete="off">
    </div>
    <div>
      <label>Época</label>
      <div class="chips">{chips_e}<button type="button" class="chip" data-f="proto" data-v="1" aria-pressed="false">Solo prototipos</button></div>
    </div>
    <div>
      <label>País</label>
      <div class="chips">{chips_n}</div>
    </div>
  </section>

  <p class="count" id="cuenta" aria-live="polite">{len(TANQUES)} tanques</p>
  <ul class="grid" id="lista">
{"".join(tarjeta(t, 0) for t in orden)}  </ul>
  <p class="empty" id="vacio" hidden>Ningún tanque coincide con la búsqueda.</p>

  <div class="section-head"><h2>Últimas novedades</h2><a href="novedades/">Ver todas</a></div>
  <ol class="novedades">
{"".join(f'    <li><time datetime="{d}">{fecha_larga(d)}</time><p>{e(txt)}</p></li>' + chr(10) for d, txt in NOVEDADES[:3])}  </ol>

  <div class="section-head"><h2>Comparador y juego</h2><a href="herramientas/">Ver herramientas</a></div>
  <ul class="eras">
    <li><a href="herramientas/comparador/">Comparador de tanques</a><p>Elige dos tanques cualesquiera de la enciclopedia y compara sus datos técnicos lado a lado.</p></li>
    <li><a href="herramientas/adivina/">Adivina el tanque</a><p>El juego diario: una fotografía real, cuatro respuestas y un tanque nuevo cada día.</p></li>
  </ul>

  <div class="section-head"><h2>Por época</h2></div>
  <ul class="eras">
{"".join(f'    <li><a href="epoca/{s}/">{n}</a><p>{a} · {sum(1 for t in TANQUES if t["epoca"] == k)} fichas. {d}</p></li>' + chr(10) for k, s, n, a, d in EPOCAS)}  </ul>

  <div class="section-head"><h2>Por país</h2></div>
  <ul class="eras">
{"".join(f'    <li><a href="pais/{PAISES[n][0]}/">{e(n)}</a><p>{sum(1 for t in TANQUES if t["nacion"] == n)} fichas.</p></li>' + chr(10) for n in naciones)}  </ul>

  <div class="section-head"><h2>Artículos</h2><a href="articulos/">Ver todos</a></div>
  <ul class="eras">
{PORTADA_ART}  </ul>
</main>

<script>
(() => {{
  const q = document.getElementById('q'), items = [...document.querySelectorAll('#lista .entry')];
  const f = {{ epoca: null, nacion: null, proto: null }};
  const aplicar = () => {{
    const txt = q.value.trim().toLowerCase(); let n = 0;
    for (const it of items) {{
      const ok = (!f.epoca || it.dataset.epoca === f.epoca) && (!f.nacion || it.dataset.nacion === f.nacion) && (!f.proto || it.dataset.proto === f.proto) && (!txt || it.dataset.texto.includes(txt));
      it.hidden = !ok; if (ok) n++;
    }}
    document.getElementById('cuenta').textContent = n + (n === 1 ? ' tanque' : ' tanques');
    document.getElementById('vacio').hidden = n > 0;
  }};
  q.addEventListener('input', aplicar);
  for (const b of document.querySelectorAll('.chip')) b.addEventListener('click', () => {{
    const on = b.getAttribute('aria-pressed') === 'true';
    for (const o of document.querySelectorAll('.chip[data-f="' + b.dataset.f + '"]')) o.setAttribute('aria-pressed', 'false');
    b.setAttribute('aria-pressed', on ? 'false' : 'true');
    f[b.dataset.f] = on ? null : b.dataset.v; aplicar();
  }});
}})();
</script>
''' + pie(0)
escribir("index.html", portada)

# ---------------------------------------------------------------- épocas
for k, slug, nombre, anios, desc in EPOCAS:
    ts = [t for t in orden if t["epoca"] == k]
    escribir(f"epoca/{slug}/index.html", head(f"Tanques de la {nombre} ({anios}) · Enciclopedia de Tanques" if k != "ew" else f"Tanques de entreguerras ({anios}) · Enciclopedia de Tanques",
             f"{desc} {len(ts)} fichas con historia, datos técnicos y fotografías.", f"epoca/{slug}/", 2) + cabecera(2, k) + f'''
<main class="wrap">
  <div class="crumbs"><a href="../../">Todos los tanques</a> › {nombre}</div>
  <section class="intro">
    <span class="kicker">{anios}</span>
    <h1>{nombre}</h1>
    <p>{desc}</p>
  </section>
  <p class="count">{len(ts)} tanques</p>
  <ul class="grid">
{"".join(tarjeta(t, 2) for t in ts)}  </ul>
</main>
''' + pie(2))

# ---------------------------------------------------------------- países
def resumen_pais(n):
    partes = []
    for k, _, nombre, _, _ in EPOCAS:
        c = sum(1 for t in TANQUES if t["nacion"] == n and t["epoca"] == k)
        if c:
            partes.append(f"{nombre}: {c}")
    return " · ".join(partes)


escribir("pais/index.html", head("Tanques por país · Enciclopedia de Tanques", "Los carros de combate de la enciclopedia ordenados por país y, dentro de cada uno, por época.", "pais/", 1) + cabecera(1, "pais") + f'''
<main class="wrap">
  <div class="crumbs"><a href="../">Todos los tanques</a> › Por país</div>
  <section class="intro">
    <span class="kicker">{len(naciones)} países</span>
    <h1>Tanques por país</h1>
    <p>Elige un país para ver qué carros de combate tuvo en cada época.</p>
  </section>
  <ul class="eras">
{"".join(f'    <li><a href="{PAISES[n][0]}/">{e(n)}</a><p>{resumen_pais(n)}</p></li>' + chr(10) for n in naciones)}  </ul>
</main>
''' + pie(1))

for n in naciones:
    slug, prep, intro = PAISES[n]
    ts = [t for t in orden if t["nacion"] == n]
    bloques = ""
    for k, _, nombre, anios, _ in EPOCAS:
        te = [t for t in ts if t["epoca"] == k]
        if te:
            bloques += f'''  <div class="section-head"><h2>{nombre}</h2><span class="kicker">{anios} · {len(te)} {"ficha" if len(te) == 1 else "fichas"}</span></div>
  <ul class="grid">
{"".join(tarjeta(t, 2, "h3") for t in te)}  </ul>
'''
    escribir(f"pais/{slug}/index.html", head(f"Tanques {prep} {n} por época · Enciclopedia de Tanques", f"{intro} {len(ts)} fichas ordenadas por época.", f"pais/{slug}/", 2, '<meta name="robots" content="noindex, follow">\n' if len(ts) <= 2 else "") + cabecera(2, "pais") + f'''
<main class="wrap">
  <div class="crumbs"><a href="../../">Todos los tanques</a> › <a href="../">Por país</a> › {e(n)}</div>
  <section class="intro">
    <span class="kicker">{len(ts)} {"ficha" if len(ts) == 1 else "fichas"}</span>
    <h1>Tanques {prep} {e(n)}</h1>
    <p>{e(intro)}</p>
  </section>
{bloques}</main>
''' + pie(2))

# ---------------------------------------------------------------- prototipos
protos = [t for t in orden if t.get("prototipo")]
bloques = ""
for k, _, nombre, anios, _ in EPOCAS:
    te = [t for t in protos if t["epoca"] == k]
    if te:
        bloques += f'''  <div class="section-head"><h2>{nombre}</h2><span class="kicker">{anios} · {len(te)} {"ficha" if len(te) == 1 else "fichas"}</span></div>
  <ul class="grid">
{"".join(tarjeta(t, 1, "h3") for t in te)}  </ul>
'''
escribir("prototipos/index.html", head("Prototipos y tanques raros · Enciclopedia de Tanques", "Carros de combate que no pasaron de prototipo: superpesados, diseños experimentales y proyectos cancelados, con su historia y sus datos.", "prototipos/", 1) + cabecera(1, "proto") + f'''
<main class="wrap">
  <div class="crumbs"><a href="../">Todos los tanques</a> › Prototipos</div>
  <section class="intro">
    <span class="kicker">{len(protos)} fichas</span>
    <h1>Prototipos y tanques raros</h1>
    <p>Carros que se construyeron en muy pocas unidades y nunca llegaron a fabricarse en serie: superpesados, ideas experimentales y proyectos cancelados. Muchos influyeron en los carros que vinieron después.</p>
  </section>
{bloques}</main>
''' + pie(1))

def ver_tambien(t):
    v = VER.get(t["slug"])
    if not v:
        return ""
    return "      <h2>Ver también</h2>\n      <ul>\n" + "".join(f'        <li><a href="../../{u}">{e(ti)}</a></li>\n' for u, ti in v) + "      </ul>\n"


# ---------------------------------------------------------------- fichas
for i, t in enumerate(orden):
    f = FOTOS[t["slug"]]
    ep = EP[t["epoca"]]
    filas = "".join(f"          <tr><th scope=\"row\">{e(k)}</th><td>{e(v)}</td></tr>\n" for k, v in t["ficha"].items())
    secciones = ""
    for titulo, clave in (("Historia y desarrollo", "historia"), ("Diseño", "diseno"), ("En servicio", "servicio")):
        secciones += f"      <h2>{titulo}</h2>\n" + "".join(f"      <p>{e(p)}</p>\n" for p in t[clave])
    juego = f'''      <h2>En Tormenta de Acero</h2>
      <p>Este carro aparece en <em>Tormenta de Acero</em>, el juego de tanques que desarrollamos, como: {e(t["juego"])}.</p>
''' if t.get("juego") else ""
    fuentes = "".join(f'        <li><a href="{e(u)}" rel="noopener">{e(n)}</a></li>\n' for n, u in f["fuentes"])
    lic = f'<a href="{e(f["licencia_url"])}" rel="noopener license">{e(f["licencia"])}</a>' if f.get("licencia_url") else e(f["licencia"])
    ant = orden[i - 1] if i else None
    sig = orden[i + 1] if i + 1 < len(orden) else None
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": t["nombre"], "inLanguage": "es", "description": t["resumen"],
                     "image": f'{SITIO}/img/{t["slug"]}.jpg', "datePublished": FECHA[t["slug"]], "dateModified": FECHA[t["slug"]],
                     "author": {"@type": "Organization", "name": "Enciclopedia de Tanques", "url": SITIO + "/"}}, ensure_ascii=False)
    escribir(f'tanques/{t["slug"]}/index.html', head(f'{t["nombre"]}: historia y datos técnicos · Enciclopedia de Tanques', t["resumen"], f'tanques/{t["slug"]}/', 2,
             f'<meta property="og:image" content="{SITIO}/img/{t["slug"]}.jpg">\n<script type="application/ld+json">{ld}</script>\n') + cabecera(2) + f'''
<main class="wrap">
  <div class="crumbs"><a href="../../">Todos los tanques</a> › <a href="../../epoca/{ep[1]}/">{ep[2]}</a> › {e(t["nombre"])}</div>
  <header class="article-head">
    <span class="kicker"><a href="../../pais/{PAISES[t["nacion"]][0]}/">{e(t["nacion"])}</a> · {e(t["tipo"])} · {t["anio"]}</span>
    <h1>{e(t["nombre"])}</h1>
    <p class="lead">{e(t["resumen"])}</p>
    <p class="fecha">Ficha publicada el {fecha_larga(FECHA[t["slug"]])}.</p>
  </header>

  <div class="sheet">
    <article class="prose">
{secciones}{juego}{ver_tambien(t)}      <h2>Fuentes</h2>
      <ul class="sources">
{fuentes}        <li>Fotografía: <a href="{e(f["pagina"])}" rel="noopener">Wikimedia Commons</a>, {e(f["autor"])}, {lic}.</li>
      </ul>
    </article>

    <aside class="infobox" aria-label="Ficha técnica">
      <figure>
        <img src="../../img/{t["slug"]}.jpg" alt="{e(alt_txt(t))}" width="{f["w"]}" height="{f["h"]}">
        <figcaption>{e(f["pie"])} Foto: {e(f["autor"])}, {lic}, vía <a href="{e(f["pagina"])}" rel="noopener">Wikimedia Commons</a>.</figcaption>
      </figure>
      <h2>Ficha técnica</h2>
      <table class="specs">
        <tbody>
{filas}        </tbody>
      </table>
    </aside>
  </div>

  <nav class="pager" aria-label="Otras fichas">
    <span>{f'← <a href="../{ant["slug"]}/">{e(ant["nombre"])}</a>' if ant else ""}</span>
    <span>{f'<a href="../{sig["slug"]}/">{e(sig["nombre"])}</a> →' if sig else ""}</span>
  </nav>
</main>
''' + pie(2))

# ---------------------------------------------------------------- acerca de
escribir("quienes-somos/index.html", head("Acerca de · Enciclopedia de Tanques",
         "Qué es la Enciclopedia de Tanques, quién la hace, cómo se comprueban los datos y de dónde salen las fotografías.", "quienes-somos/", 1) + cabecera(1, "acerca") + '''
<main class="wrap">
  <article class="plain">
    <div class="crumbs"><a href="../">Todos los tanques</a> › Acerca de</div>
    <span class="kicker">Acerca de</span>
    <h1>Qué es esta enciclopedia</h1>
    <p>La Enciclopedia de Tanques reúne fichas en español sobre carros de combate desde su aparición en 1916 hasta el final de la Guerra Fría. Cada ficha explica el origen del vehículo, cómo estaba construido y cómo se comportó en servicio, y resume sus datos técnicos en una tabla.</p>

    <h2>Quién la hace</h2>
    <p>La hace Retcheno, desde Abarán (Murcia). Nace del trabajo de documentación de <em>Tormenta de Acero</em>, un juego de tanques que desarrollamos y que incluye más de un centenar de vehículos históricos. Las fichas indican en qué versiones aparece cada carro en el juego.</p>

    <h2>Cómo se comprueban los datos</h2>
    <ul>
      <li>Los datos técnicos (peso, dimensiones, blindaje, armamento, motor, velocidad y producción) se contrastan con las fuentes enlazadas al final de cada ficha.</li>
      <li>Las cifras corresponden a la variante indicada en la tabla. Muchos carros tuvieron versiones con valores distintos; cuando es relevante, se indica.</li>
      <li>Los textos son propios. Si un dato no se ha podido confirmar, no se incluye.</li>
      <li>Si encuentras un error, escríbenos y lo corregimos.</li>
    </ul>

    <h2>Fotografías</h2>
    <p>Todas las fotografías son reales y proceden de Wikimedia Commons. Se publican bajo la licencia que indica cada ficha (dominio público o licencias Creative Commons), con el nombre de su autor y un enlace al archivo original. Algunas se han recortado o reducido de tamaño.</p>

    <h2>Contacto</h2>
    <p>Para correcciones, sugerencias de nuevas fichas o cualquier otra consulta: <a href="mailto:tatifray835@gmail.com">tatifray835@gmail.com</a>.</p>
  </article>
</main>
''' + pie(1))

# ---------------------------------------------------------------- 404
p404 = head("Página no encontrada · Enciclopedia de Tanques", "La página que buscas no existe.", "404.html", 0, '<meta name="robots" content="noindex">\n')
p404 = p404.replace('href="estilo.css"', 'href="/estilo.css"')
cab = cabecera(0).replace('href="./', 'href="/')
escribir("404.html", p404 + cab + '''
<main class="wrap">
  <article class="plain">
    <span class="kicker">Error 404</span>
    <h1>Página no encontrada</h1>
    <p>La dirección que has abierto no existe o ha cambiado. Puedes volver al <a href="/">índice de tanques</a> o usar el buscador de la portada.</p>
  </article>
</main>
''' + pie(0).replace('href="./', 'href="/'))

exec(compile((DATOS / "render_articulos.py").read_text(encoding="utf-8"), "render_articulos.py", "exec"))
exec(compile((DATOS / "render_herramientas.py").read_text(encoding="utf-8"), "render_herramientas.py", "exec"))
ART_URLS += HERR_URLS

# ---------------------------------------------------------------- novedades
_lis = "".join(f'      <li><time datetime="{d}">{fecha_larga(d)}</time><p>{e(txt)}</p></li>\n' for d, txt in NOVEDADES)
escribir("novedades/index.html", head("Novedades · Enciclopedia de Tanques", "Lo último que se ha añadido a la Enciclopedia de Tanques: fichas nuevas, artículos, batallas y herramientas, con su fecha.", "novedades/", 1)
         + cabecera(1) + f'''
<main class="wrap">
  <article class="plain">
    <div class="crumbs"><a href="../">Todos los tanques</a> › Novedades</div>
    <span class="kicker">Registro de cambios</span>
    <h1>Novedades</h1>
    <p>Lo último que se ha añadido a la enciclopedia, por fecha. Ahora mismo hay {len(TANQUES)} fichas.</p>
    <ol class="novedades">
{_lis}    </ol>
  </article>
</main>
''' + pie(1))
ART_URLS.append(("novedades/", "0.6"))

# ---------------------------------------------------------------- sitemap
urls = [("", "1.0")] + [(f"epoca/{s}/", "0.8") for _, s, _, _, _ in EPOCAS] + [("pais/", "0.7"), ("prototipos/", "0.8")] + [(f"pais/{PAISES[n][0]}/", "0.8") for n in naciones if sum(1 for t in TANQUES if t["nacion"] == n) > 2] + [(f'tanques/{t["slug"]}/', "0.9") for t in orden] + ART_URLS + [("quienes-somos/", "0.4"), ("aviso-legal/", "0.2"), ("privacidad/", "0.2")]
escribir("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
         + "".join(f"  <url><loc>{SITIO}/{u}</loc><lastmod>{HOY}</lastmod><priority>{p}</priority></url>\n" for u, p in urls) + "</urlset>\n")
print("páginas:", 1 + len(EPOCAS) + len(orden) + 3 + len(naciones), "| tanques:", len(orden))

# English publication pipeline. New Spanish strings must be added to the cache
# with english.py collect/fetch before this offline stage can succeed.
import subprocess
import sys
for script, args in [("english.py", ["apply"]), ("english_scripts.py", []),
                     ("english_polish.py", []), ("editorial.py", []),
                     ("english_polish.py", []), ("bilingual.py", []), ("check_english.py", [])]:
    subprocess.run([sys.executable, str(DATOS / script), *args], check=True)
