# Changelog

All notable changes to Chip Slicer Hierarchy are documented here.

## [1.5.0.0] - 2026-12-14

### Added

- **Copy or paste format** (free): Format → Style template → Copy or paste format opens a small panel in the visual.
  Copy writes the look of this slicer as text; paste it into another Chip Slicer Hierarchy and choose Apply. Colours,
  fonts, sizes, layout, images, badge, hierarchy and the template travel; selection behaviour (multi-select, force
  selection, leaf-only, hide blanks, default selection), the badge number format and the Accessibility card stay as
  they are in the target. Texts and fx rules are not copied. The panel closes itself after Apply.
- **Font and font size for the search box** (Pro) and **font for the value badge**.
- **Blank values read "(Blank)"** when Hide blank values is off. Until 1.4 the chip had no text.

### Changed

- **Text sizes are in points**, like Power BI's own visuals and the rest of the TCViz collection. The default chip text
  is 9 pt, the same size as the old 12 px. A size saved in an earlier version is read as points, so it looks about a
  third larger: lower it to keep the earlier look. Minimum text size is also in points (default 7).
- **Numbers follow the report's language**: the value badge in Number, Currency, Percentage and Compact uses the
  decimal and thousands separators of the report culture (1.234,5 in Spanish, 1,234.5 in English).
- **The search box shrinks** with a short slicer, together with the chips.
- The setup guide steps aside while the copy or paste format panel is open.
- **Chip text stays readable on any background**: when the text colour and the chip colour are too close (contrast
  below 3:1), the text switches to black or white. Until 1.4 this only happened with an fx colour rule; a dark fixed or
  template colour on a selected chip could leave dark text on it.

## [1.4.0.0] - 2026-11-22

### Added

- **Selections at different levels filter together.** Select a whole branch and a part of another one — all of Spain
  plus Auvergne in France — and the report shows exactly that. Until 1.3 only the deepest level was used, so Spain was
  dropped. Drilling down still narrows: Spain and then Catalonia filters Catalonia only.
- **Report theme template**, now the default: chips, value badges, the search box and the clear button take the report
  theme's colours, the first data colour as the accent.
- **Six collection styles (Pro)**: Boardroom, Ledger, Editorial, Signal, Aurora and Terrace, the same looks as the
  other visuals of the TCViz collection. Without a licence they are drawn under the "Pro preview" watermark while you
  edit; reading view shows Report theme.
- **Accessibility card**: High contrast (Automatic follows Windows; On draws black on white), **focus colour**
  and **focus width** (1–6 px), and **minimum text size** (6–24, default 8). If the text no longer fits, the chip grows.
- **Conditional formatting (fx)** on the chip colours of each level: inactive and active background and text. Power BI
  resolves the rule per row; a chip takes the rule's colour when all its rows give the same one — every chip of the
  last level, and a parent when its children agree. With a background rule and no text rule, the text switches to black
  or white if it could not be read.
- **Force selection**: the slicer always keeps a value selected. With nothing selected it selects the default values, or
  else the first one; the "All" chip and the clear button are hidden, and the last selected value cannot be removed.

### Changed

- **Text and chips shrink with a short slicer**: when the box is too low for the search box or drop-down bar and one
  row of chips, text, chips and padding shrink just enough (down to 60 %, never below 8 px or the minimum text size).
  With room to spare, the chosen sizes are used.
- A selected chip with a selected child is drawn as parent of the selection: it filters through its child, not as a
  whole branch. Screen readers announce it as partly selected.
- **The default template is now Report theme.** Reports that never chose a template change look after the update;
  choose Classic to keep the earlier look. Colours set by hand are kept.
- "Show setup tips" is now **Setup guide**, as in the rest of the collection; it offers Report theme, Classic and the
  six collection styles.
- The "Pro preview" watermark is the common one of the TCViz collection.
- High contrast wins over fx rules and templates.

### Fixed

- **Report page tooltips** on the last level are filtered to the chip under the pointer (one city), and they
  appear on hover. Until 1.3 a tooltip page received no context. A country or region has no identity of its own
  in the data Power BI sends, so on those chips the tooltip page is not filtered: it never shows one city as if
  it were the whole country.

---

## [1.3.0.0] - 2026-10-22

### Added

- **Drop-down mode (Pro).** A bar shows the current selection ("All", "Spain, France" or "3 selected"); one click
  opens the hierarchy below it, with the search box when it is on. Escape closes it, and a single-select click on a
  leaf closes it too, like a native drop-down. Without a licence it is drawn under the "Pro preview" watermark while
  you edit; in reading view the free chips are shown.
- **Style templates**: Classic (the look of earlier versions, and the default), Outline, Soft, Square, One colour and
  Dark. A template colours the three levels at once and fills in only what you have not changed yourself.
- **Setup tips** while editing: the templates in one click, and the three Pro features (search, drop-down, colour by
  value) to try on your own data.
- **Default selection by values**: "These values" plus a list such as `Spain, France`, matched at any level. Applied
  when the slicer opens with no selection; clearing it stays clear until the page is opened again.
- **Model format** for the value badge and tooltip: the measure's own format string, including dynamic format
  strings, in the report's language. "Compact" stays the default, so saved reports look the same.
- **On-object formatting**: chips, value badges, the clear button, the search box and the drop-down bar.
- **Keyboard**: one Tab stop; arrow keys move between chips; Right opens a chip with children and Left closes it;
  Enter or Space selects (Ctrl adds); Escape clears or closes the drop-down; Shift+F10 opens the context menu. Until
  now a level could only be opened with the mouse.
- **12 languages**: English, Spanish, Portuguese (Brazil, Portugal), French, German, Italian, Dutch, Polish, Japanese,
  Chinese (Simplified), Korean — including the licence notice and the watermark.
- **Start screen** with the steps and links, a font setting and a new icon.

### Changed

- **The reset button is now a round ✕**, the same as in Chip Slicer: next to the search box or the drop-down bar,
  otherwise in the top-right corner, and only when something is selected. It is on by default for new slicers;
  reports where it was turned off keep it off.

### Fixed

- **Filtering tables with a dot in their name and hierarchy levels.** The filter target is read from the column
  expression instead of splitting the query name at the first dot.
- **Codes and dates** filter with their original type (a code such as `08001` keeps its leading zero), and dates and
  numbers on the chips use the column's format.
- Interactions are blocked where Power BI disallows them, using the current host capability.
- **"First value" can be cleared.** It used to select the first chip again on every update, so the ✕, Escape or a
  bookmark without a selection could not leave the slicer clear. It now applies when the slicer opens with no selection,
  like "These values".
- A bookmark applied right after a click that did not change the filter could be ignored. The slicer now stops waiting
  for the echo of its own filter after two seconds.
- The format pane follows the language of Power BI in every card (some settings stayed in English).

---

## [1.2.0.0] - 2026-09-23

### Fixed

- **The purchase path was broken.** `notifyLicenseRequired` was raised before `notifyFeatureBlocked`. Power BI shows one notification at a time and the last call replaces the previous one, so the banner wiped out the persistent Upgrade bar; once the banner faded some ten seconds later, a free user who had just reached for a Pro feature had no way to buy at all. The sequence is now: clear any standing notice, raise the banner naming the feature, and raise the Upgrade bar 10.5 seconds later, once the banner has gone. The timer is cancelled in `destroy()`, because Power BI recreates the visual on every page change and a live timer would notify on behalf of a slicer that no longer exists.

### Added

- **Pro preview.** Turning on the search box or heat-map colouring without a licence did **nothing at all** — the setting was accepted and then ignored, which reads as a visual that is broken rather than as something to buy. Both are now drawn *working*, under a "Pro preview" watermark that names them, while you edit a report without a licence. In reading view — and anywhere the licence cannot be read, such as Publish to Web, embedding or export — the free result renders with no watermark and no prompt, so a published report never uses a feature nobody paid for. The preview is granted **per feature**, never in bulk. The watermark is a `div` built with `createElement` and `textContent`: there is no `innerHTML` anywhere in this visual, which matters more here than elsewhere because it was rejected for XSS once.

### Changed

- **The format pane is available in Spanish.** Forty keys were already written *and translated into Spanish* in `stringResources` — and none of them reached the screen: `settings.ts` never referenced them with `displayNameKey`, and `FormattingSettingsService` was built without a localization manager. Somebody did the translation work and it sat there unused. The twenty-six that matched by text keep their original key names, thirty more were added for the settings that had none, and the four field wells were localized too: 74 keys in `en-US` and `es-ES`. Three entries are identical in both languages — the product name, "Horizontal" and "Vertical".
- **Toolchain on current versions.** Tools 7.2.1, API 5.11.1 (the manifest still declared 5.10.0), TypeScript 5.5.4, `@types/node` pinned to 22 and the `qs`/`uuid` overrides. Lint had no configuration in the format `pbiviz` expects, so every build printed *"Can't run lint validation"* and packaged anyway — and that is where the certification rules are checked. `npm audit` now reports 0 vulnerabilities, lint runs clean over two files, and `pbiviz package --certification-audit` finds no external requests.

---

## [1.1.1.0] - 2026-09-15

### Fixed

- **Pro never unlocked for a paying customer.** The licence check compared
  `spIdentifier` with `chip-slicer-hierarchy-tcviz`, a plan identifier that does not
  exist in the offer. The Pro plan is `chipslicer-hierarchy-pro`. The comparison also
  used strict equality, while the Licensing API returns the full Service ID
  (`publisher.offer.plan`). The visual now uses the correct Plan ID and accepts either
  the full Service ID or the Plan ID on its own.

## [1.1.0.0] - 2026-09-10

### Added

- **Value heatmap (Pro).** With a measure in the Values well, each chip is tinted
  between two colours according to its value. The scale is normalised **per level**,
  so a child is compared against its siblings and not against the top of the
  hierarchy — otherwise every chip below the first level collapses to the same
  colour. Chip text switches between dark and light by relative luminance, so
  the label stays readable at both ends of the scale.
- **Search highlighting and result count (Pro).** Matches are marked inside the chip
  label and the number of results is shown, so an empty hierarchy reads as "no
  matches" rather than as a broken visual.
- `--free` mode in `build-test.js`, which builds with the real Free tier under a
  separate guid. Without it the licensing path cannot be tested at all: with the
  real guid Power BI serves the version installed from AppSource.

### Changed

- **A Pro setting now leads somewhere.** Turning on a Pro feature without a licence
  raises Power BI's own notification, which carries the link to obtain one. The
  setting is kept and applies as soon as the licence is active.
- Removed the in-visual "Search requires Pro" notice. It was licensing UI of our own,
  which Microsoft's guidance advises against, and it was a dead end: grey text with
  nothing to click.
- The setting and its card are now named **Search (Pro)**. The default stays `false`
  on purpose — defaulting to `true` would leave a free user with no search box and no
  explanation.
- `notifyLicenseRequired` is raised while any Pro setting is on without a licence.
  This covers the expired trial, where the user changes nothing and the feature
  disappears on its own.

### Fixed

- **Licence check accepted any plan.** `spIdentifier` was never compared, so any
  active plan the user held counted as this visual's. Harmless while the offer has a
  single plan, and wrong the moment it has two.
- **A licence in its payment grace period was treated as absent.** `Warning` is now
  accepted alongside `Active`: a paying customer must not lose features while a
  billing problem is resolved.
- **Publish to Web, embedding and PDF export asked a paying customer to buy.** In
  those environments a licence cannot be resolved, so a Pro user read as Free.
  `isLicenseUnsupportedEnv` and `isLicenseInfoAvailable` are now read and no
  notification is raised.
- **Bookmarks did not restore the selection.** The restore ran only on first load, so
  a bookmark applied later left the chips showing the previous selection while the
  report was filtered by another — and clearing filters from outside left chips marked
  with nothing behind them.
- **`supportsHighlight` was declared and not implemented.** Chips outside a
  cross-highlight are now dimmed; a parent stays lit while any of its children is.
- **`allowInteractions` was not checked** before selecting. Power BI sets it to false
  during export and in some read modes, where selecting would change the report behind
  the user's back.

### Security

- No `innerHTML` anywhere in the visual, and no lint suppression of
  `no-inner-outer-html`. Labels, including search highlighting, are built with
  `createElement` and text nodes.

## [1.0.0.4] - 2026-09-09

### Fixed

- Support URL: `supportUrl` pointed to `https://tcviz.com/support`, which returns 404.
  It now points to the GitHub Pages support page, which is the one actually served.
- Terms of Use: the published page was truncated mid-sentence and had no closing tags.
  Rewritten in full.

### Changed

- Terms of Use now describe the tiers as they are actually implemented. The previous
  text claimed the Free tier was limited to 2 hierarchy levels and 20 values per level,
  with multi-select and custom colours disabled, and listed those as Pro features. None
  of that was enforced in the code. The only Pro-gated feature is, and has always been,
  the in-visual **search box** — which the previous text did not mention at all.
  **No functionality changes for any user:** this corrects the description, not the product.

## [1.0.0.3] - 2026-08-26

### Security

- Image URL sanitization: the Images data role now only accepts Base64 data URIs
  (`data:image/*;base64,...`). External URLs (`http://`, `https://`, `blob:`, etc.)
  are silently rejected at parse time and never reach `img.src`. This eliminates
  unauthorized outbound HTTP requests and satisfies the AppSource CSP/sanitization
  requirement raised in certification review.

### Documentation

- Tips & Hints: new section "Images — Format Required & How to Generate Them" with
  four methods (Power Query, Python script, DAX/Power Query SVG, quick rules table).
- Troubleshooting: corrected the "Images not showing" entry, which previously
  stated that externally reachable URLs were required (the opposite of the current behavior).

## [1.0.0.2] - 2026-08-22

### Fixed

- Context menu added on empty space (root-container `contextmenu` handler) in
  addition to the existing per-chip menu, as required by certification feedback.

## [1.0.0.1] - 2026-08-17

### Added
- Image chips: optional image per hierarchy level (Images data role)
- Value badges: optional measure shown as a badge on each chip, with
  compact/number/currency/percent formatting

### Documentation
- Full certification, tips & hints, website product page, and YouTube
  material published, including the demo video
- Demo video: https://www.youtube.com/watch?v=Wt5CktHwN44

## [1.0.0.0] - 2026-08-17

### Added
- Initial release: hierarchical chip/pill slicer with drill-down filtering across
  Category → SubCategory → Product (up to 3 levels)
- Multi-select and leaf-only selection modes (Pro; description corrected in 1.0.0.4 — never enforced)
- Independent per-level color theming (inactive / active / parent-of-selection)
- Search box (Pro), auto-collapse siblings (Pro), configurable reset button (Pro)
- Free tier: 2 hierarchy levels, up to 20 values per level, single-select (description corrected in 1.0.0.4 — never enforced)

### Documentation
- Privacy policy, terms of use, and README published
