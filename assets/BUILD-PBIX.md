# Sample .pbix — how to build it (Chip Slicer Hierarchy 1.5)

AppSource asks for a sample `.pbix` that shows the visual working, with a page of tips. The sample in this repo is
`Model.pbix`. Tino keeps it up to date by hand: never commit a version made with a `_test` build.

## 1 — Data

1. Power BI Desktop → **Home → Get data → Text/CSV**.
2. `assets/sample-data-hierarchy.csv`: Category → Subcategory → Product, with an image per level (Base64 data URIs)
   and the `Sales` and `Target` columns. Load it.

The slicer reads up to **2,000 rows** (one row per combination of the levels), in Free and Pro.

## 2 — The visual

1. Visualizations → **… → Import a visual from a file** → the **production** `.pbiviz` of this version
   (`chipSlicerHierarchy.1.5.0.0.pbiviz`), not the `_test` build.
2. Field wells:

| Well | What goes in | Here |
|---|---|---|
| **Categories** (required) | Up to 3 fields, in order. The order is the hierarchy. | `Category`, `Subcategory`, `Product` |
| Images | One Base64 image column per level, in the same order | `CategoryImage`, `SubcategoryImage`, `ProductImage` |
| Values | One measure: the value badge and colour by value | `Sum of Sales` |
| Tooltips | Up to 5 extra fields | `Sum of Target` |

3. Add a **Table** with `Category`, `Subcategory`, `Product` and `Sales`, so a reviewer sees the filter working.
4. Add a second Chip Slicer Hierarchy (same fields, Layout = Vertical) to try **Copy or paste format**.

## 3 — Free and Pro

| Feature | Free | Pro |
|---|---|---|
| Three levels, 2,000 rows, picks at different levels that add up | Yes | Yes |
| Images, value badge, tooltips, default and forced selection | Yes | Yes |
| Report theme and six templates, per-level colours with fx, Accessibility card | Yes | Yes |
| Copy or paste format | Yes | Yes |
| **Search box** | — | Yes |
| **Colour by value** | — | Yes |
| **Drop-down mode** | — | Yes |
| **Six collection styles** (Boardroom, Ledger, Editorial, Signal, Aurora, Terrace) | — | Yes |

Without a licence, while editing, the Pro features are drawn under a "Pro preview" watermark; reading view shows the
free slicer.

## 4 — Tips & Hints page

Add a page called **Tips & Hints** and paste `docs/TIPS-AND-HINTS-PLAIN.txt` into a text box (the Markdown version is
`docs/TIPS-AND-HINTS.md`). Product page: https://tcviz.com/product/chip-slicer-hierarchy/

## 5 — Save

Save over `Model.pbix` in the repo root.
