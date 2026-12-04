#!/usr/bin/env python3
"""
Comprueba que todos los proyectos y los iconos que usa organizados.jclic
existen en esta carpeta, con las MAYÚSCULAS/minúsculas exactas
(GitHub distingue mayúsculas; Windows no).

Uso: pon este archivo junto a organizados.jclic y ejecuta
    python verificar_rutas.py
"""
import html
import os
import re
import unicodedata

RAIZ = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(RAIZ, "organizados.jclic")

xml = open(ARCHIVO, encoding="utf-8").read()
elementos = [dict(re.findall(r'(\w+)="([^"]*)"', e)) for e in re.findall(r"<menuElement ([^>]*?)/>", xml)]

rutas = set()
for a in elementos:
    if "path" in a:
        rutas.add(html.unescape(a["path"]))
    icono = html.unescape(a.get("icon", ""))
    if icono and not icono.startswith("@"):
        rutas.add(icono)


def existe_exacto(ruta):
    """True solo si cada parte de la ruta coincide exactamente en mayúsculas."""
    actual = RAIZ
    for parte in ruta.split("/"):
        try:
            nombres = os.listdir(actual)
        except OSError:
            return False
        if parte not in nombres:
            # ¿existe con otra capitalización o normalización?
            alt = [n for n in nombres
                   if unicodedata.normalize("NFC", n).lower() == unicodedata.normalize("NFC", parte).lower()]
            return ("MAYUSCULAS", alt[0]) if alt else False
        actual = os.path.join(actual, parte)
    return True


faltan, mayus = [], []
for r in sorted(rutas):
    res = existe_exacto(r)
    if res is True:
        continue
    if isinstance(res, tuple):
        mayus.append((r, res[1]))
    else:
        faltan.append(r)

print(f"Rutas revisadas: {len(rutas)}")
print(f"Correctas: {len(rutas) - len(faltan) - len(mayus)}")
if mayus:
    print(f"\nDIFIEREN EN MAYÚSCULAS ({len(mayus)}) - fallarían en GitHub:")
    for r, real in mayus:
        print(f"  pide: {r}\n  hay : ...{real}")
if faltan:
    print(f"\nNO EXISTEN ({len(faltan)}):")
    for r in faltan:
        print("  ", r)
if not faltan and not mayus:
    print("\nTodo bien: todas las rutas existen con el nombre exacto.")
