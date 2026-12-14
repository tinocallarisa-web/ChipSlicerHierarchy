# Chip Slicer Hierarchy — custom visual de Power BI

**de [TCViz](https://tcviz.com)** · versión **1.5.0.0** · Free + Pro (plan `chipslicer-hierarchy-pro`)

Segmentador de chips con hasta tres niveles. Los campos van en un solo pozo (*Categories*)
y su orden es la jerarquía: clic en un chip para filtrar, flecha para abrir sus hijos.
Filtra cada chip seleccionado con toda su rama, salvo que haya un hijo suyo seleccionado: entonces manda el hijo (bajar por la jerarquía). Si los chips que filtran están en niveles distintos, el filtro es de tuplas sobre las columnas de los niveles.

- Documentación y FAQ: https://tinocallarisa-web.github.io/ChipSlicerHierarchy/support.html
- Ficha: https://tcviz.com/product/chip-slicer-hierarchy/
- Vídeo: https://www.youtube.com/watch?v=hgMz9ef160U
- Cambios: [CHANGELOG.md](./CHANGELOG.md) · [changelog.html](./changelog.html)

## Free y Pro

- **Free**: 3 niveles y 2.000 filas, imágenes (solo `data:image/…;base64`), insignia de valor
  (Model format / Compact / Number / Currency / Percentage), tooltips, selección múltiple,
  solo hojas, forzar selección, selección por defecto (None / First value / These values),
  botón ✕, chip "All", Report theme (por defecto) y 6 plantillas más, colores por nivel con fx,
  tarjeta Accessibility, texto que encoge en un slicer bajo, on-object, teclado, 12 idiomas.
- **Free y Pro**: copiar o pegar formato (Format → Style template → Copy or paste format).

| Función | Free | Pro |
|---|---|---|
| Copy or paste format | Yes | Yes |
| Buscador, color por valor, modo desplegable, seis estilos | — | Yes |

- **Pro**: buscador, color por valor (normalizado por nivel), modo desplegable y los seis
  estilos de la colección (Boardroom, Ledger, Editorial, Signal, Aurora, Terrace).
- **Vista previa Pro**: sin licencia y solo editando, lo Pro se dibuja con la marca
  "Pro preview" y Power BI muestra su aviso y la barra Upgrade. En lectura, y donde no se
  puede leer la licencia (Publish to Web, embed, export), se ve la versión gratuita sin marca (un estilo de la colección se pinta con Report theme).

## Compilar

```bash
npm install
npm start                  # servidor de desarrollo
npm run build              # paquete .pbiviz en dist/
node build-test.js         # build de prueba con Pro forzado (guid ..._test)
node build-test.js --free  # build de prueba gratuita (guid ..._testfree)
python tools/simulador/harness.py   # simulador (Playwright) sobre la última build de prueba
python tools/i18n.py       # 12 idiomas: stringResources y src/strings.ts
```

## Estructura

- `src/visual.ts`, `src/settings.ts`, `src/strings.ts` — lógica, panel de formato y textos
- `capabilities.json`, `pbiviz.json`, `stringResources/` (12 idiomas)
- `support.html`, `privacy.html`, `terms.html`, `changelog.html` — en la raíz, servidas por GitHub Pages
- `docs/` — entregables (ficha de AppSource, web, YouTube, tips, infografía); no se sirve

## Privacidad

Sin llamadas de red, sin telemetría, sin cookies ni almacenamiento. Los enlaces de la
pantalla de inicio solo se abren al hacer clic, a través de Power BI.
[Política de privacidad](https://tinocallarisa-web.github.io/ChipSlicerHierarchy/privacy.html).

## Licencia

Software comercial. [Términos de uso](https://tinocallarisa-web.github.io/ChipSlicerHierarchy/terms.html).
El código se publica por transparencia; no se permite redistribuirlo.

Soporte: [support@tcviz.com](mailto:support@tcviz.com) ·
[Issues](https://github.com/tinocallarisa-web/ChipSlicerHierarchy/issues)
