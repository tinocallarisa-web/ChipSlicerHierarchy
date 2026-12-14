# Certification notes — Chip Slicer Hierarchy 1.5.0.0

The block below is what is pasted into Partner Center (`CERTIFICATION-NOTES-SHORT.txt`, 2,482 characters counting
CRLF; the field holds 2,500 and is cleared on every resubmission).

```
Chip Slicer Hierarchy 1.5.0.0 - GUID chipSlicerHierarchy
Repo, branch certification: https://github.com/tinocallarisa-web/ChipSlicerHierarchy/tree/certification
Docs: https://tinocallarisa-web.github.io/ChipSlicerHierarchy/support.html (+privacy, terms, changelog)
Video: https://www.youtube.com/watch?v=hgMz9ef160U

WHY THIS SUBMISSION
Replaces 1.4.0.0. Same objects/properties; new ones added. Text sizes in pt (ptToPx),
font pickers for search and value badge, numbers formatted with the host culture, free
"Copy or paste format" panel (style.copyFormat), "(Blank)" label, search box shrinks.

PRO PREVIEW
Without a licence, IN EDIT MODE ONLY, Pro features (search, colour by value, drop-down,
collection styles) render under a "Pro preview" watermark. Intentional. Reading view,
licence not resolved or unreadable: free result, no watermark.

TESTING - FREE (no plan)
1. Sample .pbix: click Spain, then a region of France: the table shows all of Spain plus
that region. Spain then Catalonia: Catalonia only. Bookmarks and sync slicers restore it.
2. Edit mode, >= 320x170 px: setup guide at the bottom. "Boardroom (Pro)": watermark,
Power BI banner, Upgrade bar ~10 s later. Reading view: Report theme, no watermark.
3. Accessibility > High contrast On: black on white. Chip Style > Force selection: a
value always stays selected. fx: Level 3 Colors > Inactive background.
4. Keyboard: Tab, arrows, Enter, Esc, Shift+F10. allowInteractions false: no filter.
5. Style template > Copy or paste format: Copy, paste the text in a 2nd slicer, Apply:
same look, its selection settings kept, panel closes. Never shown in reading view.

TESTING - PRO (plan "chipslicer-hierarchy-pro")
Search, colour by value, drop-down and collection styles: no watermark, no notice.

PERSISTPROPERTIES
Only on a click (setup guide, Apply/close in the format panel) and once when the template
changes in the format pane. Never in the selection callback. Force/default selection
use applyJsonFilter, not properties.

PRIVACY
No network, telemetry, cookies or storage. privileges: []. No innerHTML in src/. Images
only data:image/*;base64.

LICENSING
IVisualLicenseManager only. Pro if Service ID ends in ".chipslicer-hierarchy-pro",
Active or Warning. Never blocks render; failure = Free. No own licensing UI.

RENDERING EVENTS 1:1
One renderingStarted and one Finished/Failed per update(); click repaints raise none.
Full notes: docs/CERTIFICATION-NOTES.md
```

## Changes in 1.5

- objects: `searchSettings.fontFamily` and `searchSettings.fontSize`, `valueSettings.valueFontFamily`,
  `style.copyFormat` (bool). Every 1.4 object and property is kept with its name; the display name of
  `valueSettings.valueFontSize` loses "(px)".
- Text sizes are points: the number in the format pane is drawn through `ptToPx` (pt × 4/3). The chip default is
  9 pt, the same size as the old 12 px default; a size saved by an earlier version is read as points (the decision
  of the whole TCViz collection).
- Value badge numbers (Number, Currency, Percentage, Compact) use `valueFormatter` with the host culture
  (`host.locale`); Model format keeps the measure's format string.
- Copy or paste format (free): with `style.copyFormat` on, while editing, with interactions allowed and not in format
  mode, a panel built with `createElement`/`textContent` (no `innerHTML`) shows Copy, a textarea and Apply. Copy
  serialises the format objects to JSON in the textarea and tries `document.execCommand("copy")`; no clipboard read,
  no network. Apply validates the pasted JSON against the visual's own property list and writes it with **one**
  `persistProperties` call (replace), together with `style.copyFormat = false`, which closes the panel. The close
  button persists only `style.copyFormat = false`. Both happen on a click, never in `update()` or in the selection
  callback. Not copied: data, texts, fx rules, selection behaviour (multiSelect, forceSelection, leafOnly, hideBlank,
  defaultSelection), the badge number format and the Accessibility card.
- Blank values read "(Blank)" (localised) on the chip, its aria-label, its tooltip, the drop-down summary and in
  search.
- Unchanged: data roles and mapping, `privileges: []`, filters, licensing, rendering events.

## Capabilities changes in 1.4

- objects: `chipSettings.forceSelection`; `style.template` gains `report` (the new default) and the six collection
  styles (`boardroom`, `ledger`, `editorial`, `signal`, `aurora`, `terrace`); new `accessibility` (highContrast,
  focusColor, focusWidth, minTextSize). `defaultBg`, `defaultText`, `activeBg` and `activeText` of `level1Colors`,
  `level2Colors` and `level3Colors` declare a `rule` (input role `values`, selector `categories`) for conditional
  formatting. Every 1.3 object and property is kept with its name; fixed colours stay saved at the general level
  (`altConstantSelector` null), so reports made with 1.3 keep their colours.
- Unchanged: `privileges: []`, `supportsSynchronizingFilterState`, `supportsHighlight`, `supportsKeyboardFocus`,
  `supportsMultiVisualSelection`, `supportsLandingPage`, `supportsOnObjectFormatting`, data roles and mapping.

## Filter

The chips that filter are the selected chips with no selected descendant (a chip selected inside another narrows it).

- All on one level: `BasicFilter` "In" on that column, exactly as in 1.3, so bookmarks and sync slicers saved with
  1.3 are read the same.
- On different levels: `TupleFilter` (filterType 6, operator "In") on the columns of levels 1..n, one tuple per data
  path that falls inside one of the chips. Verified in Power BI Desktop with bookmarks and sync slicers.
- Targets from the column expression (`{table, column}` or `{table, hierarchy, hierarchyLevel}`); values with their
  original types (dates as ISO).
- Restore: a basic filter marks the chips of its level; a tuple filter marks the highest chip whose whole branch is
  covered. External changes are detected by comparing the filter Power BI holds with the one the current selection
  would build, so the echo of our own filter and a drill-down never reset the chips.

## Force selection and default selection

With Force selection on and nothing selected (new report, bookmark without a selection, value gone from the data),
`update()` selects the default values, or the first selectable chip, and applies the filter with `applyJsonFilter`.
Only when interactions are allowed and not in format mode. Nothing is persisted for it. The last selected chip cannot
be unselected; the All chip and the clear button are hidden.

## Conditional formatting

Power BI resolves the rule per row of the categorical view (one combination of the levels) and returns the colours in
`categories[].objects[i]`. A chip takes a rule colour only when every row under it returns the same one; otherwise it
keeps the fixed colour. High contrast wins over rules and templates.

## Build

powerbi-visuals-tools 7.2.1, API 5.11.1, ESLint 10 + eslint-plugin-powerbi-visuals (recommended), clean.
`npm audit`: 0. Playwright simulator (`tools/simulador/harness.py`) passes on the `_test` and `_testfree` builds.

---

# History (1.3.0.0 notes)

## Capabilities changes in 1.3

- objects: `general.formatString` (dynamic measure formats); `chipSettings` gains `defaultValues`, `fontFamily` and
  the `values` option of `defaultSelection`; `valueSettings.valueFormat` gains `model`; new `popup` (show, label)
  and `style` (template, guide). Every 1.2 object and property is kept with its name.
- `supportsOnObjectFormatting`, `enablePointerEventsFormatMode`, `supportsEmptyDataView`, `tooltips` (default,
  canvas). Unchanged: `supportsKeyboardFocus`, `supportsHighlight`, `supportsSynchronizingFilterState`,
  `supportsMultiVisualSelection`, `supportsLandingPage`, `privileges: []`.

## Default selection by values

Applied with `applyJsonFilter` inside `update()` only when the option is "These values", the text is set, the slicer
has no filter, a chip matches, interactions are allowed and not in format mode. Once per text while the visual
instance lives; reopening the page applies it again. Nothing is persisted for it. "First value" keeps its 1.2
behaviour.

## Filter

BasicFilter "In" on the deepest selected level. Target from the column expression
(`{table, column}` or `{table, hierarchy, hierarchyLevel}`), values with their original types (dates as ISO).

---

# History (1.2.0.0 and earlier)

The short version to paste into Partner Center lives in
[`CERTIFICATION-NOTES-SHORT.txt`](./CERTIFICATION-NOTES-SHORT.txt), written to fit the
2,500-character limit of that field, which truncates without warning and mid-word. That
field is cleared on every resubmission.

## What changed in 1.2.0.0

### The purchase path was broken

`notifyLicenseRequired` was raised before `notifyFeatureBlocked`, in the same update. Power
BI shows one notification at a time and the last call replaces the previous one, so the
banner wiped out the persistent Upgrade bar; when the banner faded some ten seconds later, a
free user who had just reached for a Pro feature was left with **no way to buy at all**.

The sequence is now: clear any standing notice, raise the banner naming the feature, and
raise the Upgrade bar 10.5 s later, once the banner has gone. The timer is cancelled in
`destroy()`, because Power BI recreates the visual on every page change and a live timer
would notify on behalf of a slicer that no longer exists.

### Pro preview

Turning on the search box or heat-map colouring without a licence did **nothing at all** —
the setting was accepted and then ignored, which reads as a visual that is broken rather
than as something worth buying. Both are now drawn *working*, under a "Pro preview"
watermark that names them, while the user edits a report without a licence.

The preview is granted **per feature**, never in bulk: inserting the visual hands out
nothing, because nothing has been asked for yet. It requires the licence to have **resolved**
and the environment to support licensing — at start-up `isPro` is false for a paying
customer too, and where the licence cannot be read (Publish to Web, embedding, export) a Pro
customer reads as Free, so the watermark there would land in front of someone who has
already paid.

In reading view the free result renders with no watermark and no prompt, so a published
report never uses a feature nobody paid for.

The watermark is a `div` built with `createElement` and `textContent`. There is no
`innerHTML` anywhere in this visual, which matters more here than elsewhere: it was rejected
for XSS once.

### Format pane in Spanish

Forty keys were already written *and translated* in `stringResources`, and none of them
reached the screen: `settings.ts` never referenced them with `displayNameKey`, and
`FormattingSettingsService` was built without a localization manager. There are now 74 keys
complete in `en-US` and `es-ES`, covering the cards, the settings and the four field wells.

### Toolchain

Tools 7.2.1, API 5.11.1 (the manifest still declared 5.10.0), TypeScript 5.5.4 and the
`qs`/`uuid` overrides. Lint had no configuration in the format `pbiviz` expects, so every
build printed *"Can't run lint validation"* and packaged anyway — and that is where the
certification rules are checked. `npm audit` reports 0 vulnerabilities, lint runs clean, and
`pbiviz package --certification-audit` finds no external requests.

## What changed in 1.1.1.0

A licence fix and nothing else. 1.1.0.0 is published.

| Problem | Consequence | Fix |
|---|---|---|
| The code compared `spIdentifier` with `chip-slicer-hierarchy-tcviz`, which is not a plan of this offer | Pro never unlocked for a buyer | The real Pro Plan ID, `chipslicer-hierarchy-pro` |
| Strict equality, while the Licensing API returns the full Service ID (`publisher.offer.plan`) | Even the right Plan ID would not have matched | `matchesPlan()` accepts the full Service ID or the Plan ID on its own |

No feature, data role, formatting property or UI changed.

## What changed in 1.1.0.0

Two things: the licensing path was wrong in ways that affected paying customers, and the
Pro tier was a single feature that few people ever discovered.

### Licensing corrections

| Problem | Consequence | Fix |
|---|---|---|
| `spIdentifier` was never compared | Any active plan the user held counted as this visual's | The plan identifier is now matched |
| Only `Active` was accepted | A licence in its payment grace period read as absent | `Warning` is accepted alongside `Active` |
| `isLicenseUnsupportedEnv` / `isLicenseInfoAvailable` ignored | In Publish to Web, embedding and PDF export a Pro customer read as Free and was asked to buy what they already own | Both are read; no notification is raised there |
| The Pro feature had no purchase path | The in-visual notice was grey text with nothing to click | Power BI's own `notifyFeatureBlocked` / `notifyLicenseRequired`, which carry the link |

The in-visual "Search requires Pro" notice has been removed. It was licensing UI of our
own, which Microsoft's guidance advises against, and it was a dead end. A Pro setting
turned on without a licence now leaves the free result on screen, keeps the setting, and
raises Power BI's notification.

`notifyLicenseRequired` is raised while any Pro setting is on without a licence, not only
at the moment of the click. This covers the expired trial, where the user changes nothing
and the feature disappears on its own.

The Pro settings default to `false` on purpose. Defaulting to `true` would leave a free
user with no search box, no heatmap and no explanation — the invisible wall this release
exists to remove.

### New Pro features

- **Value heatmap.** With a measure in the Values well, each chip is tinted between two
  colours by its value. The scale is normalised per level, so a child is compared with its
  siblings; normalising globally collapses everything below level one to one colour. Chip
  text switches between dark and light by relative luminance so the label stays
  readable at both ends.
- **Search highlighting and result count.** Matches are marked inside the label and the
  number of results is shown, so an empty hierarchy reads as "no matches" rather than as a
  broken visual.

### Gaps from 1.0.0.4 now closed

- **Bookmarks.** Restoring from the applied filter ran only on first load, so a bookmark
  applied afterwards restored nothing: the chips kept the previous selection while the
  report was filtered by another, and clearing filters from outside left chips marked with
  nothing behind them. The visual now compares Power BI's filter against what is on screen
  and acts only when they diverge; a flag discards the echo of its own filter, which would
  otherwise undo the user's click.
- **`supportsHighlight`** was declared in `capabilities.json` and implemented by nobody.
  Chips outside a cross-highlight are now dimmed to 35%; a parent stays lit while any of
  its children is. It applies only when a measure is bound, which is where highlights come
  from.
- **`allowInteractions`** is checked before selecting. Power BI sets it to false during
  export and in some read modes, where selecting would change the report behind the user's
  back.

### Security

No `innerHTML` anywhere in the visual, and no lint suppression of `no-inner-outer-html`.
Labels, including the search highlighting, are built with `createElement` and text nodes.

## Repository and public URLs

- Certification branch: https://github.com/tinocallarisa-web/ChipSlicerHierarchy/tree/certification
- Support: https://tinocallarisa-web.github.io/ChipSlicerHierarchy/support.html
- Privacy: https://tinocallarisa-web.github.io/ChipSlicerHierarchy/privacy.html
- Terms: https://tinocallarisa-web.github.io/ChipSlicerHierarchy/terms.html
- Video: https://www.youtube.com/watch?v=hgMz9ef160U

The feature summary, checklist and testing steps of earlier versions were removed in 1.4: the current ones are the
block at the top and `support.html`.
