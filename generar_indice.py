#!/usr/bin/env python3
"""
Genera index.html (catálogo con buscador) y player.html (reproductor único)
para una carpeta con muchos proyectos JClic.

Uso: coloca este archivo en la raíz de tu repositorio y ejecuta
    python generar_indice.py
Cada vez que añadas proyectos, vuelve a ejecutarlo.
"""
import html
import json
import os
import urllib.parse

CDN = "https://cdn.jsdelivr.net/npm/jclic@latest/dist/jclic.min.js"
TITULO = "Mis actividades JClic"
IGNORAR = {".git", ".github", "node_modules", "__pycache__"}
EXTENSIONES = (".jclic.zip", ".jclic")  # se prefiere el zip si hay ambos
RAIZ = os.path.dirname(os.path.abspath(__file__))


def nombre_legible(archivo):
    base = archivo
    for ext in (".jclic.zip", ".jclic.jclic", ".jclic"):
        if base.lower().endswith(ext):
            base = base[: -len(ext)]
            break
    return base.replace("_", " ").replace("-", " ").strip().capitalize()


def buscar_proyectos():
    proyectos = []
    for carpeta, subdirs, archivos in os.walk(RAIZ):
        subdirs[:] = sorted(d for d in subdirs if d not in IGNORAR and not d.startswith("."))
        zips = [a for a in archivos if a.lower().endswith(".jclic.zip")]
        sueltos = [a for a in archivos if a.lower().endswith(".jclic") and not a.lower().endswith(".jclic.zip")]
        elegidos = zips if zips else sueltos
        for a in sorted(elegidos):
            ruta = os.path.relpath(os.path.join(carpeta, a), RAIZ).replace(os.sep, "/")
            grupo = os.path.dirname(ruta) or "Sin carpeta"
            proyectos.append({"titulo": nombre_legible(a), "ruta": ruta, "grupo": grupo})
    return proyectos


PLAYER = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Actividad JClic</title>
  <style>
    body { margin: 0; font-family: system-ui, sans-serif; }
    nav { padding: 8px 12px; background: #f0f0f0; }
    #aviso { padding: 16px; }
  </style>
</head>
<body>
  <nav><a href="index.html">&larr; Volver al catálogo</a></nav>
  <div id="jclic" class="JClic" style="width:100%; height:calc(100vh - 44px);"></div>
  <div id="aviso" hidden>No se indicó ningún proyecto. Vuelve al <a href="index.html">catálogo</a>.</div>
  <script>
    var p = new URLSearchParams(location.search).get('p');
    if (p) { document.getElementById('jclic').setAttribute('data-project', p); }
    else { document.getElementById('jclic').hidden = true; document.getElementById('aviso').hidden = false; }
  </script>
  <script src="__CDN__"></script>
</body>
</html>
"""

INDEX = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITULO__</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 960px; margin: 0 auto; padding: 16px; line-height: 1.4; }
    h1 { margin-bottom: 4px; }
    #q { width: 100%; padding: 10px; font-size: 1rem; box-sizing: border-box; margin: 12px 0 20px; }
    h2 { margin: 24px 0 8px; font-size: 1.1rem; border-bottom: 1px solid #ccc; }
    ul { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 8px; }
    li a { display: block; padding: 10px 12px; border: 1px solid #ccc; border-radius: 8px; text-decoration: none; color: inherit; }
    li a:hover { background: #eef5ff; }
    .oculto { display: none; }
    #n { color: #666; }
  </style>
</head>
<body>
  <h1>__TITULO__</h1>
  <div id="n"></div>
  <input id="q" type="search" placeholder="Buscar actividad..." autofocus>
  <div id="lista"></div>
  <script>
    var proyectos = __DATOS__;
    var lista = document.getElementById('lista');
    var grupos = {};
    proyectos.forEach(function (p) { (grupos[p.grupo] = grupos[p.grupo] || []).push(p); });
    Object.keys(grupos).sort().forEach(function (g) {
      var sec = document.createElement('section');
      var h = document.createElement('h2'); h.textContent = g; sec.appendChild(h);
      var ul = document.createElement('ul');
      grupos[g].forEach(function (p) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = 'player.html?p=' + encodeURIComponent(p.ruta);
        a.textContent = p.titulo;
        li.dataset.texto = (p.titulo + ' ' + p.grupo).toLowerCase();
        li.appendChild(a); ul.appendChild(li);
      });
      sec.appendChild(ul); lista.appendChild(sec);
    });
    document.getElementById('n').textContent = proyectos.length + ' actividades';
    document.getElementById('q').addEventListener('input', function (e) {
      var t = e.target.value.toLowerCase().trim();
      document.querySelectorAll('li').forEach(function (li) {
        li.classList.toggle('oculto', t && li.dataset.texto.indexOf(t) === -1);
      });
      document.querySelectorAll('section').forEach(function (s) {
        s.classList.toggle('oculto', !s.querySelector('li:not(.oculto)'));
      });
    });
  </script>
</body>
</html>
"""


def main():
    proyectos = buscar_proyectos()
    datos = json.dumps(proyectos, ensure_ascii=False).replace("</", "<\\/")
    with open(os.path.join(RAIZ, "index.html"), "w", encoding="utf-8") as f:
        f.write(INDEX.replace("__TITULO__", html.escape(TITULO)).replace("__DATOS__", datos))
    with open(os.path.join(RAIZ, "player.html"), "w", encoding="utf-8") as f:
        f.write(PLAYER.replace("__CDN__", CDN))
    print(f"Listo: {len(proyectos)} proyectos encontrados.")
    print("Se generaron index.html y player.html")


if __name__ == "__main__":
    main()