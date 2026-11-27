# ---------------------------------------------------------------- herramientas (comparador y juego)
HERR_URLS = [("herramientas/", "0.7"), ("herramientas/comparador/", "0.8"), ("herramientas/adivina/", "0.8")]
escribir("herramientas/tanques.json", json.dumps({
    "epocas": [{"clave": k, "nombre": n} for k, _, n, _, _ in EPOCAS],
    "tanques": [{"slug": t["slug"], "nombre": t["nombre"], "nacion": t["nacion"], "epoca": t["epoca"], "anio": t["anio"], "tipo": t["tipo"],
                 "ficha": t["ficha"], "w": FOTOS[t["slug"]]["w"], "h": FOTOS[t["slug"]]["h"]} for t in orden],
}, ensure_ascii=False, separators=(",", ":")))


def pagina_herr(ruta, titulo, resumen, kicker, cuerpo, script):
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": titulo, "inLanguage": "es", "description": resumen,
                     "applicationCategory": "EducationalApplication", "operatingSystem": "Cualquiera (navegador)", "url": f"{SITIO}/{ruta}",
                     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}}, ensure_ascii=False)
    escribir(ruta + "index.html", head(f"{titulo} · Enciclopedia de Tanques", resumen, ruta, 2, f'<script type="application/ld+json">{ld}</script>\n')
             + cabecera(2, "herr") + f'''
<main class="wrap">
  <article class="plain wide">
    <div class="crumbs"><a href="../../">Todos los tanques</a> › <a href="../">Herramientas</a> › {e(titulo)}</div>
    <span class="kicker">{kicker}</span>
    <h1>{e(titulo)}</h1>
{cuerpo}  </article>
</main>
<script src="../{script}" defer></script>
''' + pie(2))


pagina_herr("herramientas/comparador/", "Comparador de tanques",
            f"Compara dos carros de combate cualesquiera de la enciclopedia: peso, blindaje, armamento, motor, velocidad y producción, lado a lado. {len(orden)} tanques de 1915 a los años noventa.",
            "Herramienta", f'''    <p class="lead">Elige dos de los {len(orden)} tanques de la enciclopedia y compara sus datos técnicos lado a lado.</p>
    <div class="selector">
      <div><label for="tanque-a">Primer tanque</label><select id="tanque-a" class="search"></select></div>
      <div><label for="tanque-b">Segundo tanque</label><select id="tanque-b" class="search"></select></div>
      <div class="botones"><button type="button" class="chip" id="intercambiar">Intercambiar</button><button type="button" class="chip" id="azar">Dos al azar</button></div>
    </div>
    <div id="resultado" aria-live="polite"><p class="empty">Cargando datos…</p></div>
    <noscript><p class="note">El comparador necesita JavaScript. También puedes consultar las <a href="../../articulos/">comparativas escritas</a>.</p></noscript>
    <h2>Comparativas comentadas</h2>
    <p>Además de esta herramienta, hay comparativas escritas que explican las diferencias entre carros rivales:</p>
    <ul>
{"".join(f'      <li><a href="../../articulos/{c["slug"]}/">{e(c["titulo"])}</a></li>' + chr(10) for c in A.COMPARATIVAS)}    </ul>
''', "comparador.js")

pagina_herr("herramientas/adivina/", "Adivina el tanque",
            "El juego diario de la Enciclopedia de Tanques: una fotografía real, cuatro respuestas y un tanque nuevo cada día. Pon a prueba lo que sabes de carros de combate.",
            "Juego diario", '''    <p class="lead">Una fotografía real y cuatro respuestas. Cada día hay un tanque nuevo, el mismo para todo el mundo, y puedes seguir practicando con fotos al azar.</p>
    <div class="adivina">
      <p class="kicker" id="titulo-ronda">Reto del día</p>
      <div id="foto" class="adivina-foto"></div>
      <p class="pista" id="pista"></p>
      <div id="opciones" class="opciones"></div>
      <div id="mensaje" aria-live="polite"></div>
      <div class="botones"><button type="button" class="chip" id="diario">Reto del día</button><button type="button" class="chip" id="practica">Otra foto al azar</button></div>
    </div>
    <h2>Tus estadísticas</h2>
    <div id="stats" class="stats"></div>
    <p class="sources">Las estadísticas se guardan solo en tu navegador y no se envían a ningún sitio. Las fotografías proceden de Wikimedia Commons; su autor y su licencia figuran en la ficha de cada tanque.</p>
    <noscript><p class="note">El juego necesita JavaScript.</p></noscript>
''', "adivina.js")

escribir("herramientas/index.html", head("Herramientas: comparador y juego · Enciclopedia de Tanques",
                                        "Comparador interactivo de tanques y juego diario para adivinar carros de combate por su fotografía.", "herramientas/", 1)
         + cabecera(1, "herr") + f'''
<main class="wrap">
  <div class="crumbs"><a href="../">Todos los tanques</a> › Herramientas</div>
  <section class="intro">
    <span class="kicker">Herramientas</span>
    <h1>Comparador y juego</h1>
    <p>Dos formas de usar los datos de la enciclopedia: comparar tanques y ponerte a prueba.</p>
  </section>
  <ul class="grid">
    <li class="entry"><a href="comparador/"><img src="../img/tiger-i.jpg" alt="" width="{FOTOS["tiger-i"]["w"]}" height="{FOTOS["tiger-i"]["h"]}" loading="lazy"><div class="entry-body"><span class="kicker">Herramienta</span><h2>Comparador de tanques</h2><p>Elige dos tanques cualesquiera y compara sus datos lado a lado.</p></div></a></li>
    <li class="entry"><a href="adivina/"><img src="../img/kugelpanzer.jpg" alt="" width="{FOTOS["kugelpanzer"]["w"]}" height="{FOTOS["kugelpanzer"]["h"]}" loading="lazy"><div class="entry-body"><span class="kicker">Juego diario</span><h2>Adivina el tanque</h2><p>Una foto, cuatro respuestas y un tanque nuevo cada día.</p></div></a></li>
  </ul>
</main>
''' + pie(1))
