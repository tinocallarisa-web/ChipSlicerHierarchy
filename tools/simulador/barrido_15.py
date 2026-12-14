# -*- coding: utf-8 -*-
"""Barrido de la 1.5 de Chip Slicer Hierarchy: copiar/pegar formato, tamaños de mosaico (chips, buscador, desplegable,
etiqueta de valor), nombres largos, vacíos, muchas filas, estilo oscuro, idiomas (formato de números) y tipografía en pt.
Reutiliza el arnés de la 1.4 (harness.py).

    node build-test.js            (o --free)
    python tools/simulador/barrido_15.py
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as h
from harness import page, upd, foto, check, eventos, dv, CHIPS, FILAS
from playwright.async_api import async_playwright

# Geometría: nada fuera del visual salvo lo que va dentro de una zona con scroll.
GEOM = """() => {
  const host = document.getElementById('host').getBoundingClientRect();
  const fuera = [];
  const scroll = el => { for (let p = el.parentElement; p && p.id !== 'host'; p = p.parentElement) {
      const cs = getComputedStyle(p); if (/(auto|scroll)/.test(cs.overflowY + cs.overflowX)) return true; } return false; };
  for (const sel of ['.csh-chip', '.csh-search input', '.csh-bar', '.csh-clear', '.csh-badge']) {
    for (const e of document.querySelectorAll(sel)) {
      const r = e.getBoundingClientRect(); if (!r.width) continue;
      const out = r.left < host.left - 0.5 || r.right > host.right + 0.5 || (!scroll(e) && (r.top < host.top - 0.5 || r.bottom > host.bottom + 0.5));
      if (out) fuera.push(sel + ' ' + (e.textContent || '').slice(0, 20) + ' ' + JSON.stringify([r.left, r.top, r.right, r.bottom].map(Math.round)));
    }
  }
  // Solapes entre chips visibles de la misma zona.
  const cs = Array.from(document.querySelectorAll('.csh-chip')).map(e => e.getBoundingClientRect()).filter(r => r.width);
  let solapes = 0;
  for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) {
    const a = cs[i], b = cs[j];
    if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) solapes++;
  }
  // La barra/buscador no tapa los chips.
  const arriba = document.querySelector('.csh-search, .csh-bar');
  let tapa = 0;
  if (arriba) { const a = arriba.getBoundingClientRect();
    for (const b of cs) if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) tapa++; }
  const fs = Array.from(document.querySelectorAll('.csh-chip')).map(e => parseFloat(getComputedStyle(e).fontSize));
  return { fuera, solapes, tapa, chips: cs.length, fsMin: Math.min(...fs), fsMax: Math.max(...fs) };
}"""


async def tam(b, label, objects, W, H, filas=None, name=None, min_fs=8):
    pg = await page(b, dv(objects, filas=filas), W=W, H=H, name=name)
    g = await pg.evaluate(GEOM)
    check(f"{label} {W}×{H}: nada fuera del visual", not g["fuera"], str(g["fuera"][:3]))
    check(f"{label} {W}×{H}: chips sin solaparse ni tapados", g["solapes"] == 0 and g["tapa"] == 0, f"solapes {g['solapes']} tapados {g['tapa']}")
    check(f"{label} {W}×{H}: texto legible (≥ {min_fs} px)", g["chips"] == 0 or g["fsMin"] >= min_fs - 0.01, f"{g['fsMin']}–{g['fsMax']} px, {g['chips']} chips")
    await eventos(pg, f"{label} {W}×{H}")
    await pg.close()


async def main():
    free = json.load(open(os.path.join(h.DROP, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"].endswith("_testfree")
    largo = [(f"Comunidad Autónoma de nombre muy largo número {i}", f"Región con un nombre todavía más largo {i}", f"Ciudad {i}", 100 + i) for i in range(6)]
    async with async_playwright() as p:
        b = await p.chromium.launch()

        print("Tamaños de mosaico")
        casos = [
            ("chips", {}),
            ("vertical", {"chipSettings": {"layout": "vertical"}}),
            ("etiqueta de valor", {"valueSettings": {"showValue": True}}),
            ("buscador (Pro)", {"searchSettings": {"showSearch": True}}),
            ("desplegable (Pro)", {"popup": {"show": True}}),
        ]
        for label, o in casos:
            for W, H in [(240, 120), (320, 200), (160, 60), (240, 40)]:
                await tam(b, label, o, W, H, name=f"t_{label.split()[0]}_{W}x{H}")

        print("Nombres largos, vacíos y muchas filas")
        await tam(b, "nombres largos", {"chipSettings": {"multiSelect": True}}, 240, 120, filas=largo, name="t_largos")
        await tam(b, "nombres largos vertical", {"chipSettings": {"layout": "vertical"}}, 240, 160, filas=largo, name="t_largos_v")
        vacios = FILAS + [(None, None, None, 5), ("Spain", None, None, 7), ("", "x", "y", 1)]
        pg = await page(b, dv({"chipSettings": {"hideBlank": False}}, filas=vacios), name="t_vacios")
        ch = [c["label"] for c in await pg.evaluate(CHIPS)]
        check("vacíos visibles: se leen '(Blank)' y ningún chip sale sin texto", any(x == "(Blank)" for x in ch) and all(x for x in ch), str(ch))
        info = await pg.evaluate("""() => { const c = Array.from(document.querySelectorAll('.csh-chip')).find(x => (x.querySelector('.csh-lbl') || x).textContent === '(Blank)');
            if (!c) return null; c.dispatchEvent(new MouseEvent('mouseenter', {clientX: 5, clientY: 5}));
            return { aria: c.getAttribute('aria-label'), tip: (window.__tip && window.__tip.dataItems || []).map(d => d.value) }; }""")
        check("vacíos: el lector de pantalla oye '(Blank)'", bool(info) and (info["aria"] or "").startswith("(Blank)"), str(info))
        check("vacíos: el tooltip dice '(Blank)'", bool(info) and "(Blank)" in info["tip"], str(info))
        await eventos(pg, "vacíos")
        await pg.close()
        pg = await page(b, dv({"chipSettings": {"hideBlank": False}, "searchSettings": {"showSearch": True}}, filas=vacios))
        await pg.fill(".csh-search input", "blank")
        await pg.wait_for_timeout(150)
        ch = [c["label"] for c in await pg.evaluate(CHIPS)]
        check("buscar 'blank' encuentra los vacíos", bool(ch) and all(x == "(Blank)" for x in ch), str(ch))
        await pg.close()
        pg = await page(b, dv({"chipSettings": {"hideBlank": False}, "popup": {"show": True}}, filas=vacios))
        await pg.click(".csh-bar")
        await pg.wait_for_timeout(150)
        await pg.click(".csh-chip:has(.csh-lbl:text-is('(Blank)')) >> nth=0")
        await pg.wait_for_timeout(150)
        resumen = await pg.evaluate("() => (document.querySelector('.csh-bar-sum') || {}).textContent")
        check("desplegable: el resumen de la barra dice '(Blank)'", "(Blank)" in (resumen or ""), str(resumen))
        await pg.close()
        pg = await page(b, dv({}, filas=vacios))
        ch = [c["label"] for c in await pg.evaluate(CHIPS)]
        check("vacíos ocultos por defecto", not any("blank" in (x or "").lower() for x in ch), str(ch))
        await pg.close()
        muchas = [(f"País {i % 40}", f"Región {i % 400}", f"Ciudad {i}", i) for i in range(5000)]
        t0 = time.time()
        pg = await page(b, dv({}, filas=muchas), name="t_muchas")
        dt = time.time() - t0
        ch = await pg.evaluate(CHIPS)
        check("5.000 filas: pinta los 40 países (+All) en menos de 3 s", len(ch) == 41 and dt < 3, f"{len(ch)} chips, {dt:.2f} s")
        await eventos(pg, "5.000 filas")
        await pg.close()

        print("Estilo oscuro y tipografía")
        pg = await page(b, dv({"style": {"template": "dark"}}), name="t_dark")
        sp = await h.chip(pg, "Spain")
        check("Dark: chip con fondo oscuro y texto claro", sp["bg"] == h.rgb("#2B2B2B") and sp["color"] == h.rgb("#E1DFDD"), str(sp))
        await pg.close()
        o = {"chipSettings": {"fontSize": 12, "fontFamily": "Georgia"}, "valueSettings": {"showValue": True, "valueFontSize": 10, "valueFontFamily": "Courier New"}}
        pg = await page(b, dv(o))
        r = await pg.evaluate("""() => { const c = document.querySelector('.csh-chip'); const bd = document.querySelector('.csh-badge');
            return { fs: parseFloat(getComputedStyle(c).fontSize), ff: getComputedStyle(c).fontFamily,
                     bfs: parseFloat(getComputedStyle(bd).fontSize), bff: getComputedStyle(bd).fontFamily }; }""")
        check("12 pt en el panel = 16 px en pantalla (como los nativos)", abs(r["fs"] - 16) < 0.01, str(r))
        check("la fuente elegida llega a los chips", "Georgia" in r["ff"], r["ff"])
        check("etiqueta de valor: su tamaño (10 pt ≈ 13,3 px) y su fuente", abs(r["bfs"] - 40 / 3) < 0.05 and "Courier" in r["bff"], str(r))
        await pg.close()
        if not free:
            pg = await page(b, dv({"searchSettings": {"showSearch": True, "fontSize": 11, "fontFamily": "Verdana"}}))
            r = await pg.evaluate("() => { const i = document.querySelector('.csh-search input'); const s = getComputedStyle(i); return [parseFloat(s.fontSize), s.fontFamily]; }")
            check("buscador: tamaño (11 pt) y fuente propios", abs(r[0] - 44 / 3) < 0.05 and "Verdana" in r[1], str(r))
            await pg.close()

        print("Idiomas: números con la cultura del informe")
        big = [(f[0], f[1], f[2], f[3] * 1000.5) for f in FILAS]
        for loc, fmt, esperado in [("es-ES", "compact", ","), ("de-DE", "number", "."), ("en-US", "number", ","), ("fr-FR", "percent", ",")]:
            pg = await page(b, dv({"valueSettings": {"showValue": True, "valueFormat": fmt}}, filas=big), locale=loc)
            t = await pg.evaluate("() => Array.from(document.querySelectorAll('.csh-badge')).map(e => e.textContent)")
            check(f"{loc} {fmt}: separador '{esperado}' en las etiquetas", t and any(esperado in x for x in t[1:]), str(t[:4]))
            await pg.close()

        print("Copiar y pegar formato")
        origen = {"style": {"copyFormat": True, "template": "soft"}, "chipSettings": {"chipRadius": 3, "fontSize": 11, "multiSelect": False},
                  "level1Colors": {"activeBg": {"solid": {"color": "#AA3300"}}}}
        pg = await page(b, dv(origen), W=640, H=320, name="t_formato")
        hay = await pg.evaluate("() => !!document.querySelector('.tcviz-formato')")
        check("editando con 'Copy or paste format': el panel aparece", hay)
        await pg.evaluate("() => { document.execCommand = () => false; }")   # sin portapapeles: el texto queda en la caja
        await pg.click(".tcviz-formato button:has-text('Copy')")
        await pg.wait_for_timeout(100)
        txt = await pg.evaluate("() => document.querySelector('.tcviz-formato textarea').value")
        try:
            j = json.loads(txt)
        except Exception:
            j = {}
        ob = j.get("objects", {})
        check("lo copiado lleva el aspecto (radio, tamaño, color, plantilla)", ob.get("chipSettings", {}).get("chipRadius") == 3 and ob.get("level1Colors", {}).get("activeBg") == "#AA3300"
              and ob.get("style", {}).get("template") == "soft", txt[:200])
        check("y no lleva lo que decide el filtro (selección múltiple) ni el propio interruptor", "multiSelect" not in ob.get("chipSettings", {}) and "copyFormat" not in ob.get("style", {}), txt[:200])
        await upd(pg, dv(origen), view_mode=0)
        check("en lectura el panel no está", not await pg.evaluate("() => !!document.querySelector('.tcviz-formato')"))
        await pg.close()
        destino = {"style": {"copyFormat": True}, "chipSettings": {"multiSelect": True}}
        pg = await page(b, dv(destino), W=640, H=320)
        await pg.fill(".tcviz-formato textarea", txt)
        await pg.click(".tcviz-formato button:has-text('Apply')")
        await pg.wait_for_timeout(100)
        per = await pg.evaluate("() => __persist[__persist.length - 1]")
        rep = {x["objectName"]: x["properties"] for x in (per or {}).get("replace", [])}
        check("pegar: guarda el aspecto en una sola llamada y cierra el panel", rep.get("chipSettings", {}).get("chipRadius") == 3 and rep.get("style", {}).get("copyFormat") is False
              and rep.get("style", {}).get("template") == "soft", json.dumps(per)[:300])
        check("pegar: conserva la selección múltiple del destino", rep.get("chipSettings", {}).get("multiSelect") is True, json.dumps(rep.get("chipSettings")))
        # La plantilla pegada no debe borrar los colores pegados (aplicarPlantilla).
        n = await pg.evaluate("() => __persist.length")
        nuevo = json.loads(json.dumps(destino))
        for o2, props in rep.items():
            nuevo.setdefault(o2, {}).update({k: ({"solid": {"color": v}} if isinstance(v, str) and v.startswith("#") else v) for k, v in props.items()})
        await upd(pg, dv(nuevo))
        tras = await pg.evaluate("(n) => __persist.slice(n)", n)
        check("la plantilla que llega con lo pegado no borra lo pegado", not any("remove" in x for x in tras), json.dumps(tras)[:200])
        await eventos(pg, "copiar y pegar")
        await pg.close()

        await b.close()
    print("\n" + ("TODO OK" if not h.FALLOS else f"{len(h.FALLOS)} FALLOS: " + "; ".join(h.FALLOS)))
    sys.exit(1 if h.FALLOS else 0)


if __name__ == "__main__":
    asyncio.run(main())
