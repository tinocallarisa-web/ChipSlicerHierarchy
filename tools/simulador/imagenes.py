# -*- coding: utf-8 -*-
"""
Imágenes de la oferta (1366×768) con el visual REAL: el bundle de la build de prueba (.tmp/drop, `node build-test.js`)
pintado en un navegador sin cabeza, con los datos de Begudes Nord (empresa ficticia, datos/demo_rtm) y la plantilla
TCViz (fondo #FAF9F5, tarjetas blancas, Poppins, paleta del tema TCViz). Misma receta que Tile Grid Map Pro 1.3.

Escribe en assets/: Screenshot_1.png (selecciones en niveles distintos), Screenshot_2.png (desplegable y buscador, Pro)
y Screenshot_3.png (Report theme y estilos de la colección),
Screenshot_4.png (copiar y pegar formato, 1.5) y Screenshot_5.png (encaje en mosaicos pequeños, 1.5). Las cifras de las tarjetas se calculan de los datos.

    node build-test.js && python tools/simulador/imagenes.py
"""
import asyncio, base64, csv, io, json, os, sys
from collections import defaultdict
from playwright.async_api import async_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATOS = r"C:\tcviz\datos\demo_rtm\csv_en\fact_spain.csv"
POPPINS = r"C:\tcviz\datos\demo_rtm\tema\Poppins"
LOGO = r"C:\tcviz\web\logos\tcviz-logo-light.svg"
ASSETS = os.path.join(ROOT, "assets")

# Paleta del tema TCViz (datos/demo_rtm/tema/TCViz.json): lo que Power BI daría al visual con ese tema.
PALETA = """colorPalette: { isHighContrast: false, foreground:{value:'#3D3929'}, background:{value:'#FFFFFF'},
    foregroundSelected:{value:'#1AEBFF'}, getColor(){ return {value:'#2B6CB0'}; } },"""

NIVELES = [("Region", "region"), ("Province", "province"), ("Town", "town")]


def leer():
    filas = list(csv.DictReader(io.open(DATOS, encoding="utf-8-sig")))
    agg, n = defaultdict(float), defaultdict(int)
    for f in filas:
        k = (f["region"], f["province"], f["town"])
        agg[k] += float(f["net_sales"] or 0)
        n[k] += 1
    # Orden por venta de la región (como un informe real ordenaría las regiones), luego provincia y ciudad.
    reg = defaultdict(float)
    for k, v in agg.items():
        reg[k[0]] += v
    claves = sorted(agg, key=lambda k: (-reg[k[0]], k[1], k[2]))
    return [(k[0], k[1], k[2], round(agg[k], 2), n[k]) for k in claves]


def dataview(filas, objects=None):
    cats = []
    for i, (nombre, col) in enumerate(NIVELES):
        cats.append({"source": {"displayName": nombre, "queryName": "fact_spain." + col, "roles": {"categories": True},
                                "expr": {"ref": col, "source": {"entity": "fact_spain"}}},
                     "values": [f[i] for f in filas]})
    vals = [{"source": {"displayName": "Net sales", "queryName": "Sum(fact_spain.net_sales)", "roles": {"values": True}, "isMeasure": True,
                        "format": "€#,0"}, "values": [f[3] for f in filas]}]
    return {"metadata": {"columns": [c["source"] for c in cats] + [v["source"] for v in vals], "objects": objects or {}},
            "categorical": {"categories": cats, "values": vals}}


def tuplas(filas, regiones_enteras, provincias):
    """Filtro de tuplas como lo escribe 1.4: regiones enteras más provincias sueltas, sobre Region y Province."""
    vistos, out = set(), []
    for r, p, *_ in filas:
        if (r in regiones_enteras or p in provincias) and (r, p) not in vistos:
            vistos.add((r, p))
            out.append([{"value": r}, {"value": p}])
    return {"$schema": "http://powerbi.com/product/schema#tuple", "filterType": 6, "operator": "In",
            "target": [{"table": "fact_spain", "column": "region"}, {"table": "fact_spain", "column": "province"}], "values": out}


def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def plantilla(pregunta, subtitulo, cuerpo, lateral, ancho_lat=300):
    fuentes = "".join(f"@font-face{{font-family:'Poppins';font-weight:{w};src:url('{uri(os.path.join(POPPINS, f), 'font/ttf')}')}}"
                      for w, f in ((400, "Poppins-Regular.ttf"), (500, "Poppins-Medium.ttf"), (600, "Poppins-SemiBold.ttf")))
    return f"""<html><head><style>{fuentes}
body{{margin:0;background:#FAF9F5;font-family:'Segoe UI',sans-serif;color:#3D3929}}
#lienzo{{width:1366px;height:768px;box-sizing:border-box;padding:22px 30px;display:flex;flex-direction:column;gap:16px}}
.cab{{display:flex;align-items:center;gap:20px}} .cab img{{height:40px}} .sep{{width:1px;height:40px;background:#DAD9D4}}
.cab h1{{font-family:Poppins;font-weight:600;font-size:25px;margin:0;line-height:1.15}}
.cab p{{margin:2px 0 0;font-size:13px;color:#6B6A63}}
.fila{{display:flex;gap:16px;flex:1;min-height:0}}
.tarjeta{{background:#fff;border-radius:10px;box-shadow:0 1px 4px rgba(61,57,41,.10);padding:14px;box-sizing:border-box}}
.lat{{width:{ancho_lat}px;display:flex;flex-direction:column;gap:14px}}
.lat h3{{font-family:Poppins;font-weight:600;font-size:14px;margin:0 0 6px;color:#2B6CB0}}
.lat p{{margin:0;font-size:13.5px;line-height:1.5;color:#535146}} .lat b{{color:#3D3929}}
.kpi .n{{font-family:Poppins;font-weight:600;font-size:30px;line-height:1.1}} .kpi .t{{font-size:12.5px;color:#6B6A63}}
.host{{position:relative;overflow:hidden}}
.titulo{{font-family:Poppins;font-weight:600;font-size:14px;margin:0 0 6px}}
</style></head><body><div id="lienzo">
<div class="cab"><img src="{uri(LOGO, 'image/svg+xml')}"><div class="sep"></div><div><h1>{pregunta}</h1><p>{subtitulo}</p></div></div>
<div class="fila">{cuerpo}<div class="lat">{lateral}</div></div></div></body></html>"""


async def montar(b, html, hosts):
    """hosts: [(id, dataview, w, h, filtros)] → crea un visual en cada uno."""
    guid = json.load(io.open(os.path.join(H.DROP, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"]
    pg = await b.new_page(viewport={"width": 1366, "height": 768}, device_scale_factor=1)
    await pg.set_content(html)
    await pg.add_style_tag(path=os.path.join(H.DROP, "visual.css"))
    stub = H.STUB
    stub = stub.replace(stub[stub.index("  colorPalette:"):stub.index("  licenseManager")], "  " + PALETA + "\n")
    await pg.add_script_tag(content=stub)
    await pg.add_script_tag(path=os.path.join(H.DROP, "visual.js"))
    for hid, dv, w, h, f, *modo in hosts:
        # viewMode 0 (lectura): sin la guía de configuración, como lo ve quien lee el informe; 1 = edición (panel de formato).
        await pg.evaluate("""([g, id, dv, w, h, f, m]) => { const v = powerbi.visuals.plugins[g].create({ element: document.getElementById(id), host: __host });
            window['v_' + id] = v; v.update({ dataViews: [dv], viewport: {width: w, height: h}, type: 2, operationKind: 0, viewMode: m, jsonFilters: f || [] }); }""",
                          [guid, hid, dv, w, h, f, modo[0] if modo else 0])
    await pg.wait_for_timeout(600)
    return pg


def eur(x):
    return f"€{x / 1e6:.1f}M" if x >= 1e6 else f"€{x / 1e3:.0f}K"


async def main():
    if not os.path.exists(os.path.join(H.DROP, "visual.js")):
        print("Falta .tmp/drop: node build-test.js"); sys.exit(2)
    filas = leer()
    total = sum(f[3] for f in filas)
    outlets = sum(f[4] for f in filas)
    sub = f"Chip Slicer Hierarchy · Begudes Nord · fictitious company · {outlets:,} outlets · 2025"
    os.makedirs(ASSETS, exist_ok=True)
    badge = {"valueSettings": {"showValue": True, "valueFormat": "compact"}, "chipSettings": {"multiSelect": True}}

    async with async_playwright() as p:
        b = await p.chromium.launch()

        # 1 · Toda Cataluña y solo la provincia de València: niveles distintos que suman.
        sel = [f for f in filas if f[0] == "Catalunya" or f[1] == "València"]
        venta, pv = sum(f[3] for f in sel), sum(f[4] for f in sel)
        W, Hh = 1000, 480
        solo = [f for f in filas if f[1] == "València"]
        vs, ps = sum(f[3] for f in solo), sum(f[4] for f in solo)
        antes = (f'<div style="display:flex;gap:16px;width:{W}px">'
                 f'<div class="tarjeta" style="flex:1"><div class="titulo" style="color:#6B6A63">Until version 1.3</div>'
                 f'<div style="font-size:13.5px;color:#535146;line-height:1.5">Only the deepest level filtered: <b>València province</b> — '
                 f'{eur(vs)}, {ps:,} outlets. Catalunya was silently dropped.</div></div>'
                 f'<div class="tarjeta" style="flex:1;border:1.5px solid #2B6CB0"><div class="titulo" style="color:#2B6CB0">Now</div>'
                 f'<div style="font-size:13.5px;color:#535146;line-height:1.5"><b>All of Catalunya plus València province</b> — '
                 f'{eur(venta)}, {pv:,} outlets: exactly what the reader picked.</div></div></div>')
        cuerpo = (f'<div style="display:flex;flex-direction:column;gap:16px"><div class="tarjeta host" id="s1" style="width:{W}px;height:{Hh}px;padding:8px"></div>'
                  f'{antes}</div>')
        lat = (f'<div class="tarjeta kpi"><div class="n">{eur(venta)}</div><div class="t">Net sales of the selection · {venta / total:.0%} of Spain</div></div>'
               f'<div class="tarjeta kpi"><div class="n">{pv:,}</div><div class="t">outlets in all of Catalunya plus València province</div></div>'
               '<div class="tarjeta"><h3>Picks at different levels add up</h3><p>A whole region and one province of another region '
               'filter together, as one Power BI filter. Drill down inside a branch and it narrows; the region you narrowed is drawn '
               'as a parent of the selection.</p></div>')
        dv1 = dataview(filas, objects=badge)
        pg = await montar(b, plantilla("Which territories are we looking at?", sub, cuerpo, lat),
                          [("s1", dv1, W - 16, Hh - 16, [tuplas(filas, {"Catalunya"}, {"València"})])])
        await pg.screenshot(path=os.path.join(ASSETS, "Screenshot_1.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()

        # 2 · Desplegable y buscador (Pro): una barra en la cabecera que se abre con la jerarquía y busca en todos los niveles.
        w2, h2 = 470, 560
        o2 = dict(badge, popup={"show": True, "label": "Territory"}, searchSettings={"showSearch": True})
        o3 = dict(badge, heatmapSettings={"showHeatmap": True})
        cuerpo = (f'<div style="display:flex;gap:16px"><div><div class="titulo">Drop-down and search <span style="font-size:11px;color:#9C87F5">PRO</span></div>'
                  f'<div class="tarjeta host" id="s2" style="width:{w2}px;height:{h2}px;padding:6px"></div></div>'
                  f'<div><div class="titulo">Colour by value <span style="font-size:11px;color:#9C87F5">PRO</span></div>'
                  f'<div class="tarjeta host" id="s3" style="width:{w2}px;height:{h2}px;padding:6px"></div></div></div>')
        lat = ('<div class="tarjeta"><h3>Drop-down mode</h3><p>The slicer folds into one bar that shows the selection, for headers and '
               'crowded pages. One click opens the hierarchy; Escape closes it.</p></div>'
               '<div class="tarjeta"><h3>Search every level</h3><p>Type “val” and the chips that match at any level appear, with the '
               'matching text marked and counted.</p></div>'
               '<div class="tarjeta"><h3>Colour by value</h3><p>Each chip tinted by its net sales, scaled within its level, so a '
               'province is compared with its neighbours, not with the whole region.</p></div>')
        pg = await montar(b, plantilla("Find any place in two keystrokes", sub, cuerpo, lat, 330),
                          [("s2", dataview(filas, objects=o2), w2 - 12, h2 - 12, []),
                           ("s3", dataview(filas, objects=o3), w2 - 12, h2 - 12, [])])
        await pg.click("#s2 .csh-bar")
        await pg.wait_for_timeout(200)
        await pg.fill("#s2 .csh-search input", "val")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(ASSETS, "Screenshot_2.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()

        # 3 · Estilos: el mismo slicer en Report theme y tres estilos de la colección, con Catalunya seleccionada.
        w3, h3 = 470, 268
        estilos = [("report", "Report theme"), ("boardroom", "Boardroom"), ("ledger", "Ledger"), ("terrace", "Terrace")]
        cat = {"$schema": "http://powerbi.com/product/schema#basic", "filterType": 1, "operator": "In",
               "target": {"table": "fact_spain", "column": "region"}, "values": ["Catalunya"]}
        celdas = "".join(f'<div><div class="titulo">{n}{"" if t == "report" else " <span style=\'font-size:11px;color:#9C87F5\'>PRO</span>"}</div>'
                         f'<div class="tarjeta host" id="e_{t}" style="width:{w3}px;height:{h3}px;padding:6px"></div></div>' for t, n in estilos)
        cuerpo = f'<div style="display:grid;grid-template-columns:repeat(2,{w3}px);gap:10px 16px;align-content:start">{celdas}</div>'
        lat = ('<div class="tarjeta"><h3>Style template</h3><p><b>Report theme</b> (free, the default) takes the colours of your report '
               'theme, like a native slicer.</p><p style="margin-top:8px">Six collection styles (Pro) — Boardroom, Ledger, Editorial, '
               'Signal, Aurora, Terrace — are the looks of the other TCViz visuals, so a page built with them looks like one piece.</p></div>'
               '<div class="tarjeta"><h3>Accessible</h3><p>High contrast on demand, focus colour and width, a minimum text size, and '
               'text that shrinks to fit a short slicer. Keyboard, screen readers, twelve languages.</p></div>')
        o_e = lambda t: {"style": {"template": t}, "chipSettings": {"multiSelect": True}, "valueSettings": {"showValue": True}}
        pg = await montar(b, plantilla("One slicer, the look of your report", sub, cuerpo, lat, 330),
                          [(f"e_{t}", dataview(filas, objects=o_e(t)), w3 - 12, h3 - 12, [cat]) for t, _ in estilos])
        await pg.screenshot(path=os.path.join(ASSETS, "Screenshot_3.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()

        # 4 · Copiar y pegar formato (1.5, gratis): el origen con el panel abierto y el texto copiado; el destino ya pegado.
        w4, h4 = 470, 610
        aspecto = {"style": {"template": "soft"},
                   "chipSettings": {"chipRadius": 14, "fontSize": 10, "fontFamily": "Georgia, serif", "multiSelect": True},
                   "valueSettings": {"showValue": True, "valueFormat": "compact", "valueFontFamily": "Georgia, serif"},
                   "level1Colors": {"activeBg": {"solid": {"color": "#8C3B2E"}}, "activeBorder": {"solid": {"color": "#8C3B2E"}}}}
        origen = json.loads(json.dumps(aspecto))
        origen["style"]["copyFormat"] = True
        cuerpo = (f'<div style="display:flex;gap:16px"><div><div class="titulo">1 · Style one slicer, choose Copy</div>'
                  f'<div class="tarjeta host" id="s4a" style="width:{w4}px;height:{h4}px;padding:6px"></div></div>'
                  f'<div><div class="titulo">2 · Paste into another one, choose Apply</div>'
                  f'<div class="tarjeta host" id="s4b" style="width:{w4}px;height:{h4}px;padding:6px"></div></div></div>')
        lat = ('<div class="tarjeta"><h3>Copy or paste format</h3><p>Free. Format → Style template → <b>Copy or paste format</b> '
               'opens a small panel in the visual. Copy the look as text, paste it into another Chip Slicer Hierarchy, Apply.</p></div>'
               '<div class="tarjeta"><h3>What travels</h3><p>Colours, fonts, sizes, layout, images, value badge, hierarchy and the '
               'template. What each slicer does — multi-select, default selection, hide blanks — stays as it is.</p></div>'
               '<div class="tarjeta"><h3>Text in points</h3><p>Font sizes in pt, like Power BI&#39;s own visuals: 9 pt here is 9 pt in a '
               'native slicer or table next to it.</p></div>')
        pg = await montar(b, plantilla("Same look on every slicer of the page", sub, cuerpo, lat, 330),
                          [("s4a", dataview(filas, objects=origen), w4 - 12, h4 - 12, [cat], 1),
                           ("s4b", dataview(filas, objects=aspecto), w4 - 12, h4 - 12, [cat])])
        await pg.evaluate("() => { document.execCommand = () => false; }")
        await pg.click("#s4a .tcviz-formato button:has-text('Copy')")
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=os.path.join(ASSETS, "Screenshot_4.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()

        # 5 · Encaje (1.5): el mismo slicer en una banda de cabecera, un mosaico pequeño, una barra lateral y un mosaico mediano.
        banda = ("t5a", 640, 56, "Header band · 640×56", {"chipSettings": {"multiSelect": True}})
        pequeno = [("t5b", 300, 130, "Small tile · 300×130", badge),
                   ("t5e", 300, 330, "Dark template · 300×330", dict(badge, style={"template": "dark"}))]
        resto = [("t5c", 200, 500, "Sidebar · 200×500", dict(badge, chipSettings={"multiSelect": True, "layout": "vertical"})),
                 ("t5d", 420, 500, "Tile · 420×500", badge)]
        celda = lambda i, w, h, n: (f'<div><div class="titulo">{n}</div>'
                                    f'<div class="tarjeta host" id="{i}" style="width:{w}px;height:{h}px;padding:4px"></div></div>')
        cuerpo = (f'<div style="display:flex;flex-direction:column;gap:14px">{celda(*banda[:4])}'
                  f'<div style="display:flex;gap:16px;align-items:flex-start"><div style="display:flex;flex-direction:column;gap:12px">{"".join(celda(*t[:4]) for t in pequeno)}</div>'
                  f'{"".join(celda(*t[:4]) for t in resto)}</div></div>')
        lat = ('<div class="tarjeta"><h3>Fits the tile you give it</h3><p>In a short box the text, chips and search box shrink just '
               'enough for one row (down to 60 %), never below the minimum text size. Long names end in an ellipsis and keep the '
               'full name in the tooltip.</p></div>'
               '<div class="tarjeta"><h3>Numbers in your language</h3><p>The value badge uses the separators of the report: '
               '1.234,5 in Spanish, 1,234.5 in English.</p></div>')
        pg = await montar(b, plantilla("From a header band to a sidebar", sub, cuerpo, lat, 330),
                          [(i, dataview(filas, objects=o), w - 8, h - 8, [cat]) for i, w, h, _, o in [banda] + pequeno + resto])
        await pg.screenshot(path=os.path.join(ASSETS, "Screenshot_5.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()

        # infographic-pro · qué añade el plan Pro, con el visual real: buscador + color por valor, y un estilo de la colección.
        w6, h6 = 500, 600
        o6 = dict(badge, searchSettings={"showSearch": True}, heatmapSettings={"showHeatmap": True})
        o7 = {"style": {"template": "boardroom"}, "chipSettings": {"multiSelect": True}, "valueSettings": {"showValue": True},
              "popup": {"show": True, "label": "Territory"}}
        cuerpo = (f'<div style="display:flex;gap:16px"><div><div class="titulo">Search + colour by value</div>'
                  f'<div class="tarjeta host" id="p1" style="width:{w6}px;height:{h6}px;padding:6px"></div></div>'
                  f'<div><div class="titulo">Drop-down mode · Boardroom style</div>'
                  f'<div class="tarjeta host" id="p2" style="width:{w6 - 120}px;height:{h6}px;padding:6px"></div></div></div>')
        filas_pro = "".join(f'<div style="display:flex;gap:8px;margin:0 0 9px"><span style="color:#3E9C5B;font-weight:600">✓</span>'
                            f'<p><b>{t}</b> — {d}</p></div>' for t, d in [
                                ("Search box", "every level, matches marked and counted"),
                                ("Colour by value", "chips tinted by their measure, within each level"),
                                ("Drop-down mode", "one bar with the selection; the tree opens on click"),
                                ("Six collection styles", "Boardroom, Ledger, Editorial, Signal, Aurora, Terrace")])
        lat = (f'<div class="tarjeta"><h3>Pro adds</h3>{filas_pro}</div>'
               '<div class="tarjeta"><h3>Free keeps</h3><p>Three levels, picks at different levels that add up, Report theme and '
               'six templates, fx colours, default and forced selection, images, value badges, copy or paste format, accessibility, '
               'keyboard, twelve languages.</p></div>'
               '<div class="tarjeta"><h3>Try before you buy</h3><p>Without a licence, Pro options are drawn under a '
               '“Pro preview” mark while you edit, on your own data.</p></div>')
        pg = await montar(b, plantilla("What the Pro plan adds", sub, cuerpo, lat, 330),
                          [("p1", dataview(filas, objects=o6), w6 - 12, h6 - 12, []),
                           ("p2", dataview(filas, objects=o7), w6 - 132, h6 - 12, [cat])])
        await pg.fill("#p1 .csh-search input", "ca")
        await pg.click("#p2 .csh-bar")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(ASSETS, "infographic-pro.png"), clip={"x": 0, "y": 0, "width": 1366, "height": 768})
        await pg.close()
        await b.close()
    print("assets/Screenshot_1-5.png e infographic-pro.png ·", f"selección {eur(venta)} ({venta / total:.0%}), {pv} puntos de venta")


if __name__ == "__main__":
    asyncio.run(main())
