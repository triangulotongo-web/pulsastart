# ---------------------------------------------------------------- artículos
TT = {t["slug"]: t for t in TANQUES}


def enlace_t(slug, depth):
    return f'<a href="{"../" * depth}tanques/{slug}/">{e(TT[slug]["nombre"])}</a>'


def pagina_articulo(ruta, titulo, resumen, kicker, cuerpo, depth, ld_tipo="Article"):
    ld = json.dumps({"@context": "https://schema.org", "@type": ld_tipo, "headline": titulo, "inLanguage": "es", "description": resumen,
                     "datePublished": HOY, "dateModified": HOY, "author": {"@type": "Organization", "name": "Enciclopedia de Tanques", "url": SITIO + "/"}}, ensure_ascii=False)
    escribir(ruta + "index.html", head(f"{titulo} · Enciclopedia de Tanques", resumen, ruta, depth, f'<script type="application/ld+json">{ld}</script>\n')
             + cabecera(depth, "art") + f'''
<main class="wrap">
  <article class="plain wide">
    <div class="crumbs"><a href="{"../" * depth}">Todos los tanques</a> › <a href="{"../" * (depth - 1)}">Artículos</a> › {e(titulo)}</div>
    <span class="kicker">{kicker}</span>
    <h1>{e(titulo)}</h1>
{cuerpo}  </article>
</main>
''' + pie(depth))


ART_URLS = [("articulos/", "0.8")]


def con_enlaces(texto, depth):
    partes = re.split(r"\{([a-z0-9-]+)\}", e(texto))
    return "".join(enlace_t(p, depth) if i % 2 else p for i, p in enumerate(partes))


for h in A.HISTORIA + A.BATALLAS:
    fi = FOTOS[h["imagen"]]
    secc = ""
    for tit, ps in h["secciones"]:
        secc += f"    <h2>{e(tit)}</h2>\n" + "".join(f"    <p>{con_enlaces(p, 2)}</p>\n" for p in ps)
    cuerpo = f'''    <p class="lead">{e(h["resumen"])}</p>
    <figure class="portada-art"><img src="../../img/{h["imagen"]}.jpg" alt="{e(alt_txt(TT[h["imagen"]]))}" width="{fi["w"]}" height="{fi["h"]}"><figcaption>{enlace_t(h["imagen"], 2)}. Foto: {e(fi["autor"])}, {e(fi["licencia"])}, vía <a href="{e(fi["pagina"])}" rel="noopener">Wikimedia Commons</a>.</figcaption></figure>
{secc}    <p class="sources">Artículo elaborado a partir de las fichas de esta enciclopedia, donde se citan las fuentes de cada dato.</p>
'''
    pagina_articulo(f"articulos/{h['slug']}/", h["titulo"], h["resumen"], h.get("kicker", "Historia"), cuerpo, 2)
    ART_URLS.append((f"articulos/{h['slug']}/", "0.8"))

for c in A.COMPARATIVAS:
    ta, tb = TT[c["a"]], TT[c["b"]]
    claves = list(dict.fromkeys(list(ta["ficha"]) + list(tb["ficha"])))
    claves = [k for k in claves if k in ta["ficha"] and k in tb["ficha"]] + [k for k in claves if not (k in ta["ficha"] and k in tb["ficha"])]
    filas = "".join(f'          <tr><th scope="row">{e(k)}</th><td>{e(ta["ficha"].get(k, "—"))}</td><td>{e(tb["ficha"].get(k, "—"))}</td></tr>\n' for k in claves)
    fa, fb = FOTOS[ta["slug"]], FOTOS[tb["slug"]]
    parrafos = "".join(f"    <p>{e(p)}</p>\n" for p in c["texto"])
    cuerpo = f'''    <p class="lead">{e(c["resumen"])}</p>
    <div class="duo">
      <figure><img src="../../img/{ta["slug"]}.jpg" alt="{e(alt_txt(ta))}" width="{fa["w"]}" height="{fa["h"]}"><figcaption>{enlace_t(ta["slug"], 2)} · {e(ta["nacion"])}, {ta["anio"]}</figcaption></figure>
      <figure><img src="../../img/{tb["slug"]}.jpg" alt="{e(alt_txt(tb))}" width="{fb["w"]}" height="{fb["h"]}"><figcaption>{enlace_t(tb["slug"], 2)} · {e(tb["nacion"])}, {tb["anio"]}</figcaption></figure>
    </div>
{parrafos}    <p class="note"><b>En resumen:</b> {e(c["veredicto"])}</p>
    <h2>Datos técnicos lado a lado</h2>
    <div class="tabla-scroll">
      <table class="specs versus">
        <thead><tr><th scope="col">Dato</th><th scope="col">{e(ta["nombre"])}</th><th scope="col">{e(tb["nombre"])}</th></tr></thead>
        <tbody>
{filas}        </tbody>
      </table>
    </div>
    <p class="sources">Datos de las fichas de la enciclopedia. Las fotos, sus autores y sus licencias se indican en cada ficha.</p>
'''
    pagina_articulo(f"articulos/{c['slug']}/", c["titulo"], c["resumen"], "Comparativa", cuerpo, 2)
    ART_URLS.append((f"articulos/{c['slug']}/", "0.8"))

for l in A.LISTAS:
    items = ""
    for i, (slug, dato, com) in enumerate(l["items"], 1):
        t = TT[slug]
        f = FOTOS[slug]
        items += f'''      <li><img src="../../img/{slug}.jpg" alt="{e(alt_txt(t))}" width="{f["w"]}" height="{f["h"]}" loading="lazy">
        <div><span class="kicker">{i} · {e(t["nacion"])}</span><h2>{enlace_t(slug, 2)}</h2><p class="dato">{e(dato)}</p><p>{e(com)}</p></div></li>
'''
    cuerpo = f'''    <p class="lead">{e(l["resumen"])}</p>
    <p>{e(l["intro"])}</p>
    <ol class="ranking">
{items}    </ol>
'''
    pagina_articulo(f"articulos/{l['slug']}/", l["titulo"], l["resumen"], "Lista", cuerpo, 2)
    ART_URLS.append((f"articulos/{l['slug']}/", "0.8"))

_sin_tildes = str.maketrans("áéíóúñÁÉÍÓÚÑ", "aeiounAEIOUN")
gl = ""
for k, v in sorted(A.GLOSARIO, key=lambda x: x[0].lower().translate(_sin_tildes)):
    ancla = re.sub(r"[^a-z0-9]+", "-", k.lower().translate(_sin_tildes)).strip("-")
    gl += f'      <dt id="{ancla}">{e(k)}</dt><dd>{e(v)}</dd>\n'
pagina_articulo("articulos/glosario/", "Glosario de términos de carros de combate",
                "Qué significan glacis, mantelete, Ausf., APFSDS, carga hueca, cazacarros y otros términos técnicos de los carros de combate, explicados en español.",
                "Glosario", f'    <p class="lead">Los términos técnicos que aparecen en las fichas, explicados de forma sencilla.</p>\n    <dl class="glosario">\n{gl}    </dl>\n', 2, "DefinedTermSet")
ART_URLS.append(("articulos/glosario/", "0.7"))

cro = ""
for y in sorted({t["anio"] for t in TANQUES}):
    ts = sorted((t for t in TANQUES if t["anio"] == y), key=lambda t: t["nombre"])
    enl = " · ".join(enlace_t(t["slug"], 2) + f' <small>({e(t["nacion"])})</small>' for t in ts)
    cro += f'      <li><span class="anio">{y}</span><p>{enl}</p></li>\n'
ult = max(t["anio"] for t in TANQUES)
pri = min(t["anio"] for t in TANQUES)
pagina_articulo("articulos/cronologia/", f"Cronología de los carros de combate ({pri}–{ult})",
                f"Todos los tanques de la enciclopedia ordenados por año, de {pri} a {ult}.",
                "Línea del tiempo", f'    <p class="lead">Todos los carros de la enciclopedia por año de entrada en servicio o, en los prototipos, de construcción.</p>\n    <ol class="crono">\n{cro}    </ol>\n', 2)
ART_URLS.append(("articulos/cronologia/", "0.7"))


def tarjeta_art(url, titulo, resumen, kicker, slug_img):
    f = FOTOS[slug_img]
    return f'''      <li class="entry"><a href="{url}"><img src="../img/{slug_img}.jpg" alt="" width="{f["w"]}" height="{f["h"]}" loading="lazy"><div class="entry-body"><span class="kicker">{kicker}</span><h3>{e(titulo)}</h3><p>{e(resumen)}</p></div></a></li>
'''


idx = '  <div class="section-head"><h2>Historia</h2></div>\n  <ul class="grid">\n' + "".join(tarjeta_art(f'{h["slug"]}/', h["titulo"], h["resumen"], "Historia", h["imagen"]) for h in A.HISTORIA) + "  </ul>\n"
idx += '  <div class="section-head"><h2>Batallas</h2></div>\n  <ul class="grid">\n' + "".join(tarjeta_art(f'{h["slug"]}/', h["titulo"], h["resumen"], h["kicker"], h["imagen"]) for h in A.BATALLAS) + "  </ul>\n"
idx += '  <div class="section-head"><h2>Comparativas</h2></div>\n  <ul class="grid">\n' + "".join(tarjeta_art(f'{c["slug"]}/', c["titulo"], c["resumen"], "Comparativa", c["a"]) for c in A.COMPARATIVAS) + "  </ul>\n"
idx += '  <div class="section-head"><h2>Listas y récords</h2></div>\n  <ul class="grid">\n' + "".join(tarjeta_art(f'{l["slug"]}/', l["titulo"], l["resumen"], "Lista", l["items"][0][0]) for l in A.LISTAS) + "  </ul>\n"
idx += '  <div class="section-head"><h2>Para consultar</h2></div>\n  <ul class="eras">\n    <li><a href="glosario/">Glosario</a><p>Qué significan glacis, mantelete, Ausf., APFSDS y otros términos.</p></li>\n    <li><a href="cronologia/">Cronología</a><p>Todos los tanques ordenados por año.</p></li>\n  </ul>\n'
escribir("articulos/index.html", head("Artículos: comparativas, listas, glosario y cronología · Enciclopedia de Tanques",
                                      "Comparativas entre tanques rivales, listas de récords, glosario de términos y cronología de los carros de combate.", "articulos/", 1)
         + cabecera(1, "art") + f'''
<main class="wrap">
  <div class="crumbs"><a href="../">Todos los tanques</a> › Artículos</div>
  <section class="intro">
    <span class="kicker">Artículos</span>
    <h1>Comparativas, listas y más</h1>
    <p>Comparativas entre carros rivales, récords, un glosario de términos y la cronología completa.</p>
  </section>
{idx}</main>
''' + pie(1))

