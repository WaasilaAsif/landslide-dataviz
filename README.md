# Landslide Data Visualization — CS 366 Term Project

**Team:** Waasila · Mehak · Hamza · Ahmad
**Dataset:** NASA Global Landslide Catalog (GLC), 11,033 records, 31 columns, 1988–2017
**Message:** *The data shows where we are watching, not where the earth is falling.*
**Story order (report + presentation):** Mehak (where: bias) → Waasila (when: what we can trust) → Hamza (deaths: outliers & Pakistan) → Ahmad (what + reduction) → Mehak closes with the message.

## Contents

1. [Overview: who does what](#overview-who-does-what)
2. [Repo structure](#repo-structure)
3. [Setup](#setup)
4. [How we work in parallel](#how-we-work-in-parallel)
5. [Shared rules](#shared-rules-for-everyone)
6. [Timeline](#phase-timeline)
7. Per-person tasks: [Waasila](#-waasila-when-were-watching-time) · [Mehak](#-mehak-where-were-watching-reporting-bias) · [Hamza](#-hamza-deaths-outliers-and-pakistan) · [Ahmad](#-ahmad-what-happened--data-reduction)
8. [Requirement checklist](#requirement-checklist)

---

## Overview: who does what

| Person | Story | Tool | Cleaning file | Chart notebook | Extra |
|---|---|---|---|---|---|
| Waasila | When: time & seasonality | Power BI | `src/cleaning/c1_structure_time.py` | `04_when_time` | Runs cleaning pipeline, pushes final `master_clean.csv` |
| Mehak | Where: reporting bias | Tableau | `src/cleaning/c2_location.py` | `02_where_bias` | Ties the narrative together |
| Hamza | Deaths: outliers & Pakistan | Tableau | `src/cleaning/c3_impact.py` | `03_deaths_outliers` | Assembles final Tableau dashboard |
| Ahmad | What + data reduction | Power BI | `src/cleaning/c4_categories.py` | `05_reduction_compare` | Assembles final Power BI report + slides |

**Everyone does the same amount:** 1 cleaning file + 2 tool charts + 1 Python chart + 1 before/after cleaning visual + their report sections + ~3–4 min of the presentation.

### All 12 charts

| # | Owner | Tool | Chart | Interactive |
|---|---|---|---|---|
| 1 | Waasila | Power BI | Month × region heatmap | slicer |
| 2 | Waasila | Power BI | Yearly event count, 2010 marked | drill |
| 3 | Waasila | Python | Hemisphere + Pakistan monthly small multiples | — |
| 4 | Mehak | Tableau | World map: events vs deaths per event |   |
| 5 | Mehak | Tableau | Events vs deaths per country (log scatter) |   |
| 6 | Mehak | Python | Missing data %, rich vs other | — |
| 7 | Hamza | Tableau | Yearly deaths with Kedarnath toggle |   parameter |
| 8 | Hamza | Tableau | Fatal share by setting & trigger |   filter |
| 9 | Hamza | Python | Deaths-per-event outliers + Pakistan | — |
| 10 | Ahmad | Power BI | Raw vs aggregated map (before/after) |   |
| 11 | Ahmad | Power BI | Category × trigger treemap |   cross-filter |
| 12 | Ahmad | Python | Stratified sample vs full data | — |

**Dashboards:** Tableau = charts 4, 5, 7, 8 (Hamza). Power BI = charts 1, 2, 10, 11 (Ahmad).

---

## Repo structure

```
landslide-dataviz/
├── README.md                     ← this file (everything you need)
├── requirements.txt
├── data/
│   ├── raw/glc_raw.csv           ← never edited
│   └── clean/master_clean.csv    ← only created by 01_cleaning_pipeline
├── src/cleaning/                 ← one cleaning file per person
│   ├── c1_structure_time.py      (Waasila)
│   ├── c2_location.py            (Mehak)
│   ├── c3_impact.py              (Hamza)
│   └── c4_categories.py          (Ahmad)
├── notebooks/
│   ├── 01_cleaning_pipeline.ipynb  ← runs all 4 cleaning files, checks schema, saves master_clean
│   ├── 02_where_bias.ipynb         (Mehak)
│   ├── 03_deaths_outliers.ipynb    (Hamza)
│   ├── 04_when_time.ipynb          (Waasila)
│   └── 05_reduction_compare.ipynb  (Ahmad)
├── figures/                      ← exported charts (<#>_<short_name>.png)
├── tableau/                      ← .twbx files (Mehak, Hamza)
├── powerbi/                      ← .pbix files (Waasila, Ahmad)
└── docs/
    ├── decisions.md              ← cleaning decisions: agree BEFORE cleaning
    ├── schema.md                 ← exact column names of master_clean.csv
    └── cleaning_log.md           ← every cleaning step, for the report
```

---


---

## How we work in parallel

Cleaning is split **by column group**: each person cleans the columns their own story uses, in their own file. Nobody waits on one person.

1. **Together first (~30 min):** agree on `docs/decisions.md` and `docs/schema.md`. This is the only sequential step at the start.
2. **In parallel:** write your cleaning function (touch only your columns). Run `notebooks/01_cleaning_pipeline.ipynb` to test; it lists schema columns still missing, so you can see whose step isn't done.
3. **Charts in parallel:** write charts against the **schema column names** using whatever `master_clean.csv` exists now. Your charts mostly use your own columns, so you mostly depend on yourself.
4. **At the end (sequential):** Waasila reviews all cleaning, runs the pipeline, pushes the final `master_clean.csv`. Everyone refreshes charts and dashboards: same column names, nothing breaks.

Only real dependency left: charts mixing two people's columns (e.g. deaths by trigger) need both cleaning files pushed.

---


## Shared rules for everyone

- Use **only** the column names in `docs/schema.md`.
- Only edit your own files. `git pull` before you start and before you push.
- Colours: use this **one colorblind-safe palette** for all charts (validated for colour-blindness):

  | Slot | Hex | Use |
  |---|---|---|
  | 1 | `#257de0` blue | main series / single-colour charts |
  | 2 | `#f47230` orange | second category / highlight |
  | 3 | `#00b894` aqua | third category |
  | 4 | `#f2a600` yellow | fourth category |
  | — | `#9c9c9c` grey | other / unknown |
  | Sequential | `#cce3fd` → `#0e3d7e` (light → dark blue) | heatmaps, maps by magnitude |

  Always assign colours in this order. Orange, aqua and yellow are low-contrast on white, so those charts need visible labels or a legend.
- Every chart needs: a title that states the finding (not just "Deaths by year"), axis labels with units, a source line ("Source: NASA Global Landslide Catalog"), and readable font size.
- Export every chart to `figures/` as `<#>_<short_name>.png`. Screenshot interactive ones too.
- For each chart write 3–4 lines in the report: **why this chart type, why this encoding, what it shows, Issue identified.**
- Log every cleaning step in `docs/cleaning_log.md` (what, why, rows/cols before → after).

---

## Phase timeline

| When | What | Who |
|---|---|---|
| Before 4 pm | Comment on every row of `docs/decisions.md` in the group. Start no-data work (report sections below marked 🟢) | Everyone |
| 4:00–4:30 | Lock `decisions.md` + `schema.md`. Agree on palette | Waasila finalizes |
| 4:30 → | Cleaning files + charts **in parallel**. Build charts on whatever `master_clean.csv` the pipeline gives you now | Everyone |
| Tonight | All 4 cleaning files pushed → Waasila runs pipeline → final `master_clean.csv` pushed → everyone refreshes charts | Everyone |
| Tonight | Test copy-paste of one dummy sheet/visual into the assembly file | Hamza (Tableau), Ahmad (Power BI) |
| Next | Dashboards assembled, report sections in the shared Google Doc, slides | Everyone |
| Last | One full timed run-through (12–15 min) | Everyone |

---

## Waasila: "When we're watching" (time)

**Tool:** Power BI · **Also:** runs the cleaning pipeline, final review of cleaning

### Cleaning: `src/cleaning/c1_structure_time.py`
- [ ] Drop redundant / derivable columns (write a reason for each in the log)
- [ ] Parse `event_date`, apply year range (decision #1)
- [ ] Duplicates (same date + lat + lon) and `test` rows: inspect, then decide (#8, #9)
- [ ] Create `year`, `month`, `hemisphere`
- [ ] Before/after cleaning visual: column count + missingness before vs after
- [ ] Run `01_cleaning_pipeline.ipynb` once all four files are in; push final `master_clean.csv`

### Charts
| # | Tool | Chart | Question it answers | Encoding | Interaction |
|---|---|---|---|---|---|
| 1 | Power BI | Month × region heatmap | When do landslides happen in each region? | Rows = region/country, columns = month, colour = event count (sequential palette) | Country/region slicer |
| 2 | Power BI | Yearly event count line, 2010 marked | Did landslides increase, or did reporting? | x = year, y = events, annotation at 2010 | Drill year → month |
| 3 | Python | Hemisphere small multiples + Pakistan | Is seasonality real once we compare within a place? | 2–3 panels: N monthly, S monthly, Pakistan monthly (trigger as colour) | Static |

**Reduction (owns):** monthly aggregation. Justify: daily records are sparse and noisy; monthly shows the seasonal signal.
**Check before claiming:** what changed in NASA's collection in 2010 (cite NASA's documentation).

### Report sections
-  Dataset description & source (can start now)
- Cleaning overview (combines everyone's log)
- Aggregation (reduction technique #1)
- Insight: within-country seasonality survives the reporting bias

### Presentation (~3 min)
Dataset intro + before/after cleaning + seasonality insight

---

##  Mehak: "Where we're watching" (reporting bias)

**Tool:** Tableau

### Cleaning: `src/cleaning/c2_location.py`
- [ ] Fill missing `country_name` from latitude/longitude (#7)
- [ ] `country_group` (rich / other) using the agreed list (#11)
- [ ] `location_accuracy_km`: ordinal/numeric version of `location_accuracy`
- [ ] `admin_division_population`: 0 → missing (#6)
- [ ] Before/after cleaning visual: missing country count before vs after

### Charts
| # | Tool | Chart | Question it answers | Encoding | Interaction |
|---|---|---|---|---|---|
| 4 | Tableau | World map | Where are landslides reported vs where do they kill? | Circle size = events, colour = deaths per event | Hover tooltip, filter by country group |
| 5 | Tableau | Scatter: events vs deaths per country | Do more reports mean more deaths? | x = events (log), y = deaths (log), label top countries | Hover |
| 6 | Python | Missing data % by field, rich vs other | Whose records are incomplete, and in which fields? | Grouped bar, fields on x | Static |

**Also show:** share of records from top sources (e.g. Oregon DOT) as a supporting stat or small bar.

### Report sections
-  Main narrative / overall message (can start now)
-  Ethics: reporting bias, English-language news bias, privacy (location data), sensitive data (deaths)
- Accessibility: palette, labels, contrast, alt text
- Insight: more reports ≠ more deaths

### Presentation (~3–4 min)
Opens with the hook (US vs India/China) + closes with the final message

---

## Hamza: Deaths, outliers and Pakistan

**Tool:** Tableau · **Also:** assembles the final Tableau dashboard (charts 4, 5, 7, 8)

### Cleaning: `src/cleaning/c3_impact.py`
- [ ] `fatality_count` / `injury_count`: keep missing as missing, never 0 (#5)
- [ ] `fatal` flag (deaths > 0)
- [ ] Outlier detection (IQR or log-scale), `is_extreme` flag; justify the threshold (#10)
- [ ] Before/after cleaning visual: deaths distribution with outliers flagged

### Charts
| # | Tool | Chart | Question it answers | Encoding | Interaction |
|---|---|---|---|---|---|
| 7 | Tableau | Yearly deaths with Kedarnath toggle | How much does one row change the story? | Bar/line by year | **Parameter:** include/exclude Kedarnath |
| 8 | Tableau | Fatal share by setting and trigger | Which settings are deadliest *in the record*? | Horizontal bar, sorted, n shown on each bar | Filter setting/trigger |
| 9 | Python | Deaths-per-event distribution + Pakistan | What do outliers look like; how is Pakistan's toll built? | Log-scale box/histogram; Pakistan: total deaths vs fatal records vs largest record | Static |

**Issue identified you must write:** "deadliest in the record" may be reporting bias (poorer countries record mostly fatal events).

### Report sections
- Outlier treatment + justification (keep and flag, don't delete real disasters)
- Insights: Kedarnath sensitivity, deadliest settings + Issue identified
- Pakistan conclusion: one row dominates vs many reports add up

### Presentation (~3 min)
Kedarnath toggle demo + Pakistan ending

---

## Ahmad: What happened + data reduction

**Tool:** Power BI · **Also:** assembles the final Power BI report (charts 1, 2, 10, 11) + slides

### Cleaning: `src/cleaning/c4_categories.py`
- [ ] Merge `unknown` / `other` / missing values (#4)
- [ ] `trigger_group` mapping (#2)
- [ ] `mudslide` decision (#3)
- [ ] `landslide_size` as ordered category
- [ ] `human_caused` flag
- [ ] Before/after cleaning visual: trigger `value_counts` before vs after mapping

### Charts
| # | Tool | Chart | Question it answers | Encoding | Interaction |
|---|---|---|---|---|---|
| 10 | Power BI | Raw points map vs aggregated map | Why reduce? (11k overlapping dots are unreadable) | Left: all points; right: country or hex aggregation | Side by side |
| 11 | Power BI | Category × trigger composition | What kinds of landslides, triggered by what? | Treemap or stacked bar | Cross-filter with other visuals |
| 12 | Python | Stratified sample vs full data | Does a sample keep the same distribution? | Overlaid histograms / bars per category | Static |

**Reduction (owns):** spatial aggregation (+ stratified sampling check). Compare with Waasila's monthly aggregation: what each one keeps and what it loses.

### Report sections
- Reduction technique #2 + comparison of methods
- Visualization design choices: why each chart type and encoding (collect 3–4 lines from everyone)
- Slides assembly

### Presentation (~3 min)
Reduction before/after + Power BI dashboard demo

---

## Requirement checklist

| Requirement | Covered by |
|---|---|
| ≥10k records, 5+ variable types | Dataset section (Waasila) |
| Missing values with justification | Hamza (deaths), Mehak (country, population), Ahmad (categories) |
| Redundant attributes removed | Waasila |
| Outliers treated + justified | Hamza |
| Inconsistent categories standardized | Ahmad |
| Before/after documentation | Everyone's cleaning visual + `cleaning_log.md` |
| ≥1 reduction technique, justified | Waasila (aggregation), Ahmad (spatial + sampling) |
| ≥6 visuals, ≥2 interactive | 12 charts + 2 dashboards; interactive: 1, 2, 4, 5, 7, 8, 10, 11 |
| Misleading-representation avoidance | Hamza (log scales, Kedarnath), Mehak (per-event rates, not raw totals) |
| Accessibility | Mehak (section), everyone (palette + labels) |
| Ethics: bias, privacy, sensitive data | Mehak |
| Insights + narrative | Everyone's insight; Mehak ties them together |
| 15–20 page report | ~4–5 pages each |
| 12–15 min presentation | ~3–4 min each |
