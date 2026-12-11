"""Genera el sitio estatico en app/dist a partir de app/site/proyectos.json.

Uso:  python3 app/build.py
- index.html con la lista de proyectos
- proyectos/<id>.html: una pagina por proyecto (asi CloudFront cuenta visitas por proyecto, HU-04)
- 404.html
Solo usa la libreria estandar de Python.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SITE = BASE / "site"
DIST = BASE / "dist"


def e(texto):
    return html.escape(str(texto or ""))


def pagina(titulo, cuerpo, raiz=""):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<link rel="stylesheet" href="{raiz}styles.css">
</head>
<body>
<header><a href="{raiz}index.html" class="marca">Portafolio académico</a></header>
<main>
{cuerpo}
</main>
<footer>Sitio estático servido con Amazon S3 + CloudFront · Equipo Peregal · GTN 2026-2</footer>
</body>
</html>
"""


# revisar el JSON antes de publicar
def validar(proyectos):
    errores, ids = [], set()
    for n, p in enumerate(proyectos, 1):
        faltan = [c for c in ("id", "titulo", "imagen") if not p.get(c)]
        if faltan:
            errores.append(f"Proyecto {n}: falta {', '.join(faltan)}")
            continue
        pid, imagen = str(p["id"]), str(p["imagen"])
        if not re.fullmatch(r"[a-z0-9-]+", pid):
            errores.append(f"Proyecto {n}: id '{pid}' solo admite minúsculas, números y guiones")
        if pid in ids:
            errores.append(f"Proyecto {n}: id '{pid}' repetido")
        ids.add(pid)
        if not imagen.startswith("https://") and not (SITE / imagen).is_file():
            errores.append(f"Proyecto {n}: no existe la imagen '{imagen}'")
    if errores:
        sys.exit("Error en proyectos.json:\n" + "\n".join(errores))


def main():
    try:
        datos = json.loads((SITE / "proyectos.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        sys.exit(f"proyectos.json mal escrito (línea {error.lineno}): {error.msg}")
    proyectos = datos["proyectos"]
    validar(proyectos)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE, DIST, ignore=shutil.ignore_patterns("proyectos.json"))
    (DIST / "proyectos").mkdir(exist_ok=True)

    tarjetas = []
    for p in proyectos:
        pid = p["id"]
        tarjetas.append(f"""<a class="tarjeta" href="proyectos/{e(pid)}.html">
  <img src="{e(p.get('imagen'))}" alt="{e(p['titulo'])}" loading="lazy">
  <h2>{e(p['titulo'])}</h2>
  <p>{e(p.get('resumen'))}</p>
  <span class="meta">{e(p.get('materia'))} · {e(p.get('semestre'))}</span>
</a>""")

        enlace = (f'<p><a class="boton" href="{e(p["enlace"])}">Ver proyecto</a></p>'
                  if p.get("enlace") else "")
        detalle = f"""<article class="detalle">
  <img src="../{e(p.get('imagen'))}" alt="{e(p['titulo'])}">
  <h1>{e(p['titulo'])}</h1>
  <p class="meta">{e(p.get('autores'))} · {e(p.get('materia'))} · {e(p.get('semestre'))}</p>
  <p>{e(p.get('descripcion'))}</p>
  {enlace}
  <p><a href="../index.html">← Volver al portafolio</a></p>
</article>"""
        (DIST / "proyectos" / f"{pid}.html").write_text(
            pagina(p["titulo"], detalle, raiz="../"), encoding="utf-8")

    inicio = f"""<section class="intro">
  <h1>Proyectos destacados</h1>
  <p>{e(datos.get('programa'))} — {e(datos.get('universidad'))}</p>
</section>
<section class="rejilla">
{chr(10).join(tarjetas)}
</section>"""
    (DIST / "index.html").write_text(pagina("Portafolio académico", inicio), encoding="utf-8")
    (DIST / "404.html").write_text(
        pagina("Página no encontrada", '<h1>Página no encontrada</h1><p><a href="/index.html">Ir al inicio</a></p>', raiz="/"),
        encoding="utf-8")
    print(f"Sitio generado en {DIST} ({len(proyectos)} proyectos)")


if __name__ == "__main__":
    main()
