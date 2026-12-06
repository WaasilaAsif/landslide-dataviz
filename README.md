# Landslide Data Visualization — CS 366 Term Project

**Dataset:** NASA Global Landslide Catalog (GLC), 11,033 records, 31 columns, 1988–2017
**Message:** *The data shows where we are watching, not where the earth is falling.*

## How the work is split (built for parallel work)

Cleaning is split **by column group**: each person cleans the columns their own story needs, in their own `.py` file. Nobody waits on one person.

| Person | Cleaning file | Chart notebook | Dashboard | Charts | Report sections |
|---|---|---|---|---|---|
| Waasila | `src/cleaning/c1_structure_time.py` + runs `01_cleaning_pipeline` | `04_when_time` | — | Month × region heatmap (interactive), yearly trend marked at 2010 | Dataset description, cleaning overview, aggregation |
| Member 2 | `src/cleaning/c2_location.py` | `02_where_bias` | `powerbi/` | Events vs deaths world map (interactive), missingness rich vs other | Main narrative, ethics & bias, accessibility |
| Member 3 | `src/cleaning/c3_impact.py` | `03_deaths_outliers` | — | Yearly deaths with/without Kedarnath, Pakistan totals vs fatal records, fatal share by setting/trigger | Insights, outlier treatment, Pakistan conclusion |
| Ahmad | `src/cleaning/c4_categories.py` | `05_reduction_compare` | `tableau/` | Spatial aggregation vs raw points | Second reduction method, visualization design choices, slides |

Each person also writes the cleaning-log rows and report paragraphs for **their own** cleaning file.

## The only two things that must happen first (about 30 min, together)

1. Fill in `docs/decisions.md` (category mappings, Kedarnath, year range, "rich" countries).
2. Agree on `docs/schema.md`: the exact column names in `master_clean.csv`.

After that, everything runs in parallel.

## Workflow

1. Write your cleaning function in your `src/cleaning/` file. Only touch the columns you own.
2. Run `notebooks/01_cleaning_pipeline.ipynb` yourself to test. It runs all four steps and lists the schema columns that are still missing.
3. Push your `.py` file. Whoever pulls and reruns the pipeline gets everyone's latest cleaning.
4. Write charts against the **schema column names**. Your charts mostly use your own columns, so you mostly depend on yourself.
5. Tableau / Power BI: build on the current `master_clean.csv` now; refresh the data source when the final one lands (same column names = nothing breaks).

## Work that needs no data at all: start immediately

- Report: dataset description & source, ethics, accessibility, design-choice reasoning
- Slide skeleton and narrative order
- Colorblind-safe palette chosen once for everyone (put it in this README)

## Rules

1. **Only edit your own files.** Notebooks and `.twbx` / `.pbix` files merge badly.
2. **`git pull` before you start and before you push.**
3. `data/raw/` is never edited. Nobody edits `master_clean.csv` by hand; it only comes from the pipeline notebook.
4. Renaming a schema column? Tell the group first.
5. All numbers in the report and slides come from the final `master_clean.csv`.
6. Export charts to `figures/` as `<notebook#>_<short_name>.png`.

## Setup

```bash
git clone <repo-url>
cd landslide-dataviz
pip install -r requirements.txt
```

**Colab:** File → Open notebook → GitHub tab; save with File → Save a copy in GitHub. For `src/` imports in Colab, clone the repo inside the Colab session (`!git clone <repo-url>`) and open the notebook from there.

## Checklist

- [ ] decisions.md + schema.md agreed
- [ ] All four cleaning files done, pipeline runs with no missing schema columns
- [ ] Final `master_clean.csv` pushed
- [ ] All charts in `figures/`, notebooks pushed, dashboards refreshed
- [ ] Report sections drafted in the shared Google Doc
- [ ] Slides assembled, one full run-through
