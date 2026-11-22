# -*- coding: utf-8 -*-
"""Simulador Playwright de Chip Slicer Hierarchy 1.4: filtro jerárquico (tuplas cuando hay niveles distintos, básico
cuando no), restauración de un filtro de tuplas, bajar por la jerarquía (España y luego Cataluña = solo Cataluña),
Forzar selección, Report theme por defecto, alto contraste On, foco, tamaño mínimo, texto que encoge en un slicer bajo,
fx por fila con unanimidad, estilos de la colección (Pro) y eventos de render 1:1.
Datos: Begudes Nord (ficticia), país > región > ciudad.

    node build-test.js            (o --free para el camino sin licencia)
    python tools/simulador/harness.py
"""
import asyncio, io, json, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas")
DROP = os.path.join(ROOT, ".tmp", "drop")
FALLOS = []

STUB = r"""
window.__ev = []; window.__persist = []; window.__filters = [];
window.powerbi = { visuals: { plugins: {} }, extensibility: {}, FilterAction: { merge: 0, remove: 1 } };
(function(){
 window.__host = {
  eventService: { renderingStarted(){ __ev.push('S'); }, renderingFinished(){ __ev.push('F'); }, renderingFailed(o,m){ __ev.push('X'); console.error('FAILED', m); } },
  createSelectionManager(){ return { select(){ return Promise.resolve([]); }, clear(){ return Promise.resolve(); }, getSelectionIds(){ return []; },
     hasSelection(){ return false; }, registerOnSelectCallback(cb){ window.__onSel = cb; }, showContextMenu(){ return Promise.resolve(); } }; },
  createSelectionIdBuilder(){ const k=[]; return { withCategory(c,i){ k.push(c.source.queryName+'='+c.values[i]); return this; },
     withMeasure(){ return this; }, withSeries(){ return this; }, createSelectionId(){ const key=k.join('|'); return { key, getKey(){return key;}, equals(o){return o&&o.key===key;} }; } }; },
  createLocalizationManager(){ return { getDisplayName(k){ return k; } }; },
  tooltipService: { enabled(){ return true; }, show(o){ window.__tip = o; }, move(o){ window.__tipMove = o; }, hide(){} },
  subSelectionService: { subSelect(){}, updateRegionOutlines(){} },
  hostCapabilities: { allowInteractions: true }, locale: window.__locale || 'en-US',
  colorPalette: { isHighContrast: !!window.__sysHC, foreground:{value: window.__sysHC ? '#FFFF00' : '#252423'}, background:{value: window.__sysHC ? '#000000' : '#FFFFFF'},
    foregroundSelected:{value:'#1AEBFF'}, getColor(k){ return {value:'#118DFF'}; } },
  licenseManager: { getAvailableServicePlans(){ return Promise.resolve({ plans: [], isLicenseUnsupportedEnv: false, isLicenseInfoAvailable: true }); },
     notifyFeatureBlocked(){ return Promise.resolve(true); }, notifyLicenseRequired(){ return Promise.resolve(true); }, clearLicenseNotification(){ return Promise.resolve(true); } },
  persistProperties(p){ __persist.push(p); }, launchUrl(){},
  applyJsonFilter(f, o, p, a){ __filters.push({f, a}); },
 };
})();
"""

FILAS = [
    ("Spain", "Catalonia", "Barcelona", 420), ("Spain", "Catalonia", "Girona", 120), ("Spain", "Madrid", "Madrid", 510),
    ("Spain", "Andalusia", "Seville", 230), ("Spain", "Andalusia", "Malaga", 190),
    ("France", "Occitanie", "Toulouse", 150), ("France", "Occitanie", "Montpellier", 110),
    ("France", "Auvergne-Rhone-Alpes", "Lyon", 260), ("France", "Auvergne-Rhone-Alpes", "Grenoble", 90),
    ("Portugal", "Lisbon", "Lisbon", 300), ("Portugal", "Norte", "Porto", 210),
]
COLS = [("Country", "Geo.Country"), ("Region", "Geo.Region"), ("City", "Geo.City")]


def dv(objects=None, filas=None, fx=None, niveles=3, medida=True):
    filas = filas or FILAS
    cats = []
    for i, (n, q) in enumerate(COLS[:niveles]):
        tabla, col = q.split(".")
        c = {"source": {"displayName": n, "queryName": q, "roles": {"categories": True}, "expr": {"ref": col, "source": {"entity": tabla}}},
             "values": [f[i] for f in filas]}
        cats.append(c)
    if fx:
        cats[0]["objects"] = fx
    vals = []
    if medida:
        vals.append({"source": {"displayName": "Cases", "queryName": "Sum(Geo.Cases)", "roles": {"values": True}, "isMeasure": True, "format": "#,0"},
                     "values": [f[3] for f in filas]})
    return {"metadata": {"columns": [c["source"] for c in cats] + [v["source"] for v in vals], "objects": objects or {}},
            "categorical": {"categories": cats, "values": vals}}


def rgb(h):
    h = h.lstrip("#")
    return f"rgb({int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)})"


def check(name, ok, detail=""):
    print(f"  {'OK   ' if ok else 'FALLO'} {name}{'  — ' + detail if detail else ''}")
    if not ok: FALLOS.append(name)


async def page(browser, data, W=640, H=300, sys_hc=False, name=None, filters=None, view_mode=1, locale="en-US"):
    guid = json.load(io.open(os.path.join(DROP, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"]
    pg = await browser.new_page(viewport={"width": W, "height": H})
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.set_content(f"<html><body style='margin:0;background:#FFFFFF'><div id='host' style='position:relative;width:{W}px;height:{H}px;overflow:hidden'></div></body></html>")
    await pg.add_style_tag(path=os.path.join(DROP, "visual.css"))
    await pg.add_script_tag(content=f"window.__sysHC = {json.dumps(sys_hc)}; window.__locale = {json.dumps(locale)};")
    await pg.add_script_tag(content=STUB)
    await pg.add_script_tag(path=os.path.join(DROP, "visual.js"))
    await pg.evaluate("(g) => { window.__v = powerbi.visuals.plugins[g].create({ element: document.getElementById('host'), host: __host }); }", guid)
    pg.__errs = errs
    pg.__dims = (W, H)
    await upd(pg, data, filters, view_mode)
    if name:
        await foto(pg, name)
    return pg


async def foto(pg, name):
    os.makedirs(OUT, exist_ok=True)
    await pg.screenshot(path=os.path.join(OUT, name + ".png"))


async def upd(pg, data, filters=None, view_mode=1):
    W, H = pg.__dims
    await pg.evaluate("([dv, W, H, f, vm]) => __v.update({ dataViews: dv ? [dv] : [], viewport: {width: W, height: H}, type: 2, operationKind: 0, viewMode: vm, jsonFilters: f || [] })",
                      [data, W, H, filters, view_mode])
    await pg.wait_for_timeout(150)


async def eventos(pg, label):
    ev = await pg.evaluate("() => __ev.join('')")
    check(f"{label}: sin errores y eventos de render 1:1", not pg.__errs and ev.count("S") == ev.count("F") and "X" not in ev and ev.count("S") > 0,
          f"eventos {ev} {pg.__errs[:2]}")


CHIPS = """() => Array.from(document.querySelectorAll('.csh-chip')).map(c => { const l = c.querySelector('.csh-lbl'); const r = c.getBoundingClientRect();
    return { key: c.dataset.key, label: l ? l.textContent : c.textContent, on: c.getAttribute('aria-pressed') === 'true', bg: c.style.backgroundColor,
             color: c.style.color, border: c.style.borderColor, fs: parseFloat(getComputedStyle(c).fontSize), h: r.height, w: r.width, y: r.top }; })"""


async def chip(pg, label):
    ch = await pg.evaluate(CHIPS)
    return next((c for c in ch if c["label"] == label), None)


async def clic(pg, label, ctrl=False):
    loc = pg.locator(".csh-chip", has=pg.locator(".csh-lbl", has_text=label)).first
    await loc.click(modifiers=["Control"] if ctrl else [])
    await pg.wait_for_timeout(120)


async def ultimo_filtro(pg):
    return await pg.evaluate("() => __filters.length ? __filters[__filters.length - 1] : null")


async def main():
    free = json.load(io.open(os.path.join(DROP, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"].endswith("_testfree")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        multi = {"chipSettings": {"multiSelect": True}}

        print("Base: Report theme por defecto")
        pg = await page(b, dv(), name="01_base")
        ch = await pg.evaluate(CHIPS)
        check("All + 3 países", len(ch) == 4, str([c["label"] for c in ch]))
        spain = await chip(pg, "Spain")
        check("Report theme: chip inactivo con el gris del tema (no el de Classic)", spain["bg"] != rgb("#F3F4F6"), spain["bg"])
        allc = ch[0]
        check("Report theme: 'All' activo con el acento del tema (#118DFF)", allc["bg"] == rgb("#118DFF"), allc["bg"])
        for _ in range(3):
            await upd(pg, dv())
        await eventos(pg, "cuatro actualizaciones")
        await pg.close()

        print("Filtro jerárquico")
        pg = await page(b, dv(multi))
        await clic(pg, "Spain")
        f = await ultimo_filtro(pg)
        check("España sola: filtro básico sobre Country", f["f"]["filterType"] == 1 and f["f"]["target"]["column"] == "Country" and f["f"]["values"] == ["Spain"], json.dumps(f["f"])[:160])
        await clic(pg, "Catalonia")
        f = await ultimo_filtro(pg)
        check("España y luego Cataluña: solo Cataluña (bajar por la jerarquía)", f["f"]["filterType"] == 1 and f["f"]["target"]["column"] == "Region" and f["f"]["values"] == ["Catalonia"], json.dumps(f["f"])[:160])
        await clic(pg, "Catalonia")   # quitar Cataluña: vuelve a España
        await clic(pg, "France")
        await clic(pg, "Auvergne-Rhone-Alpes")
        f = await ultimo_filtro(pg)
        ff = f["f"]
        tuplas = sorted(tuple(e["value"] for e in t) for t in ff.get("values", []))
        esperado = sorted({(r[0], r[1]) for r in FILAS if r[0] == "Spain"} | {("France", "Auvergne-Rhone-Alpes")})
        check("España + Auvergne (Francia): filtro de tuplas sobre Country y Region", ff["filterType"] == 6 and [t["column"] for t in ff["target"]] == ["Country", "Region"],
              json.dumps(ff)[:200])
        check("las tuplas son toda España y Auvergne, sin el resto de Francia", tuplas == esperado, str(tuplas))
        check("esquema de tuplas", ff.get("$schema", "").endswith("#tuple"), ff.get("$schema", ""))
        fr = await chip(pg, "France")
        check("Francia (solo Auvergne) no se ve como España entera: 'mixed' y otro color", fr and not fr["on"] and fr["bg"] != (await chip(pg, "Spain"))["bg"]
              and await pg.evaluate("() => Array.from(document.querySelectorAll('.csh-chip')).some(c => c.getAttribute('aria-pressed') === 'mixed')"), str(fr))
        await foto(pg, "02_tuplas")
        n = await pg.evaluate("() => __filters.length")
        await upd(pg, dv(multi), filters=[ff])   # el eco de nuestro filtro
        await upd(pg, dv(multi), filters=[ff])   # un redimensionado: no hay divergencia
        sel = [c["label"] for c in await pg.evaluate(CHIPS) if c["on"]]
        check("el eco y un update posterior no cambian la selección", sorted(sel) == ["Auvergne-Rhone-Alpes", "Spain"], str(sel))
        check("y no se vuelve a aplicar filtro", await pg.evaluate("() => __filters.length") == n)
        await eventos(pg, "filtro jerárquico")
        await pg.close()

        print("Restaurar un filtro de tuplas (marcador)")
        pg = await page(b, dv(multi), filters=[ff], name="03_restaurado")
        sel = sorted(c["label"] for c in await pg.evaluate(CHIPS) if c["on"])
        check("vuelve como España (rama entera) y Auvergne", sel == ["Auvergne-Rhone-Alpes", "Spain"], str(sel))
        await upd(pg, dv(multi), filters=[])
        sel = [c["label"] for c in await pg.evaluate(CHIPS) if c["on"]]
        check("un marcador sin filtro limpia la selección", sel in ([], ["All"]), str(sel))
        await pg.close()

        print("Filtro básico de 1.3 (marcadores viejos)")
        viejo = {"$schema": "http://powerbi.com/product/schema#basic", "target": {"table": "Geo", "column": "City"}, "filterType": 1, "operator": "In", "values": ["Lyon", "Porto"]}
        pg = await page(b, dv(multi), filters=[viejo])
        sel = sorted(c["label"] for c in await pg.evaluate(CHIPS) if c["on"])
        check("se restaura por nivel como antes (Lyon, Porto)", sel == ["Lyon", "Porto"], str(sel))
        await pg.close()

        print("Forzar selección")
        o = {"chipSettings": {"forceSelection": True, "multiSelect": False}}
        pg = await page(b, dv(o), name="04_forzar")
        f = await ultimo_filtro(pg)
        sel = [c["label"] for c in await pg.evaluate(CHIPS) if c["on"]]
        check("sin selección: selecciona el primer valor y filtra", sel == ["Spain"] and f and f["f"]["values"] == ["Spain"], f"{sel} {f and f['f'].get('values')}")
        labels = [c["label"] for c in await pg.evaluate(CHIPS)]
        check("sin chip 'All'", "All" not in labels, str(labels))
        check("sin botón ✕", await pg.evaluate("() => !document.querySelector('.csh-clear')"))
        n = await pg.evaluate("() => __filters.length")
        await clic(pg, "Spain")
        check("el último valor no se puede quitar", (await chip(pg, "Spain"))["on"] and await pg.evaluate("() => __filters.length") == n + 1 or (await chip(pg, "Spain"))["on"])
        await upd(pg, dv(o), filters=[])
        await upd(pg, dv(o), filters=[])
        sel = [c["label"] for c in await pg.evaluate(CHIPS) if c["on"]]
        check("un marcador sin selección vuelve a seleccionar", sel == ["Spain"], str(sel))
        o2 = {"chipSettings": {"forceSelection": True, "defaultSelection": "values", "defaultValues": "Lisbon"}}
        pg2 = await page(b, dv(o2))
        sel = sorted(c["label"] for c in await pg2.evaluate(CHIPS) if c["on"])
        check("con 'These values': selecciona esos valores", "Lisbon" in sel, str(sel))
        await eventos(pg, "forzar selección")
        await pg.close(); await pg2.close()

        print("Accesibilidad")
        o = {"accessibility": {"highContrast": "on", "focusColor": {"solid": {"color": "#D00000"}}, "focusWidth": 5}}
        pg = await page(b, dv(o), name="05_hc_on")
        spain = await chip(pg, "Spain")
        allc = (await pg.evaluate(CHIPS))[0]
        check("HC On: inactivo blanco con texto y borde negros", spain["bg"] == rgb("#FFFFFF") and spain["color"] == rgb("#000000") and spain["border"] == rgb("#000000"), str(spain))
        check("HC On: activo negro con texto blanco", allc["bg"] == rgb("#000000") and allc["color"] == rgb("#FFFFFF"), str(allc))
        fv = await pg.evaluate("() => [document.getElementById('host').style.getPropertyValue('--csh-focus'), document.getElementById('host').style.getPropertyValue('--csh-focus-w')]")
        check("HC On: foco negro de 5 px", fv == ["#000000", "5px"], str(fv))
        fm = await pg.evaluate("() => __v.getFormattingModel().cards.map(c => c.uid)")
        check("tarjeta Accessibility en el panel, la última", any("accessibility" in u for u in fm) and "accessibility" in fm[-1], str(fm))
        await pg.close()
        pg = await page(b, dv(), sys_hc=True, name="06_hc_windows")
        spain = await chip(pg, "Spain")
        check("HC de Windows: fondo negro y borde amarillo del sistema", spain["bg"] == rgb("#000000") and spain["border"] == rgb("#FFFF00"), str(spain))
        await pg.close()
        pg = await page(b, dv({"accessibility": {"minTextSize": 16}, "chipSettings": {"fontSize": 9, "chipHeight": 20}}))
        ch = await pg.evaluate(CHIPS)
        check("tamaño mínimo 16: todos los chips ≥ 16 px y más altos", all(c["fs"] >= 16 for c in ch) and all(c["h"] >= 16 * 1.3 + 8 - 0.5 for c in ch), str([(c["fs"], c["h"]) for c in ch]))
        await pg.close()

        print("Slicer bajo: el texto encoge")
        pg = await page(b, dv(), W=640, H=38, name="07_bajo")
        ch = await pg.evaluate(CHIPS)
        check("chips más bajos que 34 y texto entre 8 y 12 px", all(c["h"] < 34 for c in ch) and all(8 <= c["fs"] < 12 for c in ch), str([(c["fs"], c["h"]) for c in ch]))
        check("la fila de chips cabe en el alto", all(c["y"] + c["h"] <= 38 + 0.5 for c in ch), str([(c["y"], c["h"]) for c in ch]))
        await upd(pg, dv())
        pg.__dims = (640, 300)
        await upd(pg, dv())
        ch = await pg.evaluate(CHIPS)
        check("con sitio, los tamaños elegidos (12 px, 34 px)", all(c["fs"] == 12 and abs(c["h"] - 34) < 0.6 for c in ch), str([(c["fs"], c["h"]) for c in ch]))
        await pg.close()

        print("fx por fila")
        colores = {"Spain": "#AA0000", "France": "#0000AA", "Portugal": "#00AA00"}
        fx = []
        for r in FILAS:
            fx.append({"level1Colors": {"defaultBg": {"solid": {"color": colores[r[0]]}}},
                       "level2Colors": {"defaultBg": {"solid": {"color": "#555555" if r[2] != "Girona" else "#999999"}}}})
        o = {"style": {"template": "classic"}, "chipSettings": {"multiSelect": True}}
        pg = await page(b, dv(o, fx=fx))
        ch = {c["label"]: c for c in await pg.evaluate(CHIPS)}
        check("nivel 1: cada país con el color de su regla (todas sus filas coinciden)", all(ch[k]["bg"] == rgb(v) for k, v in colores.items()), str({k: ch[k]["bg"] for k in colores}))
        check("sin regla de texto sobre fondo oscuro: texto legible", ch["Spain"]["color"] in (rgb("#FFFFFF"), rgb("#1F2937")), ch["Spain"]["color"])
        await clic(pg, "Spain")
        ch = {c["label"]: c for c in await pg.evaluate(CHIPS)}
        check("nivel 2: Madrid toma la regla (una sola fila)", ch["Madrid"]["bg"] == rgb("#555555"), ch["Madrid"]["bg"])
        check("nivel 2: Cataluña no (Barcelona y Girona dan colores distintos): color fijo", ch["Catalonia"]["bg"] == rgb("#E8F5F4"), ch["Catalonia"]["bg"])
        await foto(pg, "08_fx")
        await eventos(pg, "fx")
        await pg.close()

        print("Estilos de la colección")
        pg = await page(b, dv({"style": {"template": "boardroom"}}), name="09_boardroom")
        spain = await chip(pg, "Spain")
        marca = await pg.evaluate("() => { const w = document.querySelector('.tcviz-wm'); return w && w.style.display !== 'none' ? w.textContent : ''; }")
        if free:
            check("sin licencia, editando: Boardroom dibujado bajo la marca 'Pro preview'", spain["bg"] == rgb("#16263D") and "Pro preview" in marca, f"{spain['bg']} {marca}")
            await upd(pg, dv({"style": {"template": "boardroom"}}), view_mode=0)
            spain = await chip(pg, "Spain")
            marca = await pg.evaluate("() => { const w = document.querySelector('.tcviz-wm'); return w && w.style.display !== 'none' ? w.textContent : ''; }")
            check("sin licencia, lectura: Report theme y sin marca", spain["bg"] != rgb("#16263D") and not marca, f"{spain['bg']} {marca}")
        else:
            check("Pro: Boardroom sin marca de agua", spain["bg"] == rgb("#16263D") and not marca, f"{spain['bg']} {marca}")
        await eventos(pg, "estilos")
        await pg.close()

        print("Tooltip con identidad")
        pg = await page(b, dv(multi))
        await pg.hover(".csh-chip >> text=France")
        await pg.wait_for_timeout(100)
        ids = await pg.evaluate("() => (window.__tip && window.__tip.identities || []).map(i => i.key)")
        check("un país (varias filas) no lleva identidad: la página de tooltip no enseña una ciudad como si fuera el país", ids == [], str(ids))
        await pg.close()
        hoja = next(f for f in FILAS if f[2])
        pg = await page(b, dv(multi))
        await pg.click(f".csh-chip >> text={hoja[0]}")
        await pg.wait_for_timeout(100)
        await pg.click(f".csh-chip >> text={hoja[1]}")
        await pg.wait_for_timeout(100)
        await pg.hover(f".csh-chip >> text={hoja[2]}")
        await pg.wait_for_timeout(100)
        ids = await pg.evaluate("() => (window.__tip && window.__tip.identities || []).map(i => i.key)")
        check("un chip del último nivel lleva una sola identidad (su fila)", len(ids) == 1, str(ids))
        await pg.mouse.move(5, 5, steps=1)
        await pg.hover(f".csh-chip >> text={hoja[2]}", position={"x": 6, "y": 6})
        await pg.wait_for_timeout(50)
        mv = await pg.evaluate("() => (window.__tipMove && window.__tipMove.identities || []).length")
        check("al mover el ratón el tooltip conserva la identidad (sin clic)", mv == 1, str(mv))
        await pg.close()

        print("Guía de configuración")
        pg = await page(b, dv(), W=640, H=360, name="10_guia")
        g = await pg.evaluate("() => Array.from(document.querySelectorAll('.csh-g-btn')).map(b => b.textContent)")
        check("la guía ofrece Report theme, Classic y los seis estilos", g[:2] == ["Report theme", "Classic"] and sum("(Pro)" in x for x in g[:8]) == 6, str(g))
        await pg.close()

        await b.close()
    print("\n" + ("TODO OK" if not FALLOS else f"{len(FALLOS)} FALLOS: " + "; ".join(FALLOS)))
    sys.exit(1 if FALLOS else 0)


if __name__ == "__main__":
    asyncio.run(main())
