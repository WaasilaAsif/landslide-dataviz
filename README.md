<div align="center">

# Landslides Beyond the Records

**CS 366 Data Visualization term project NUST SEECS**

*The data shows where we are watching not where the earth is falling*

Waasila Asif · Mehak Chaudhry · Hamza Muhammad Iqbal · Muhammad Ahmad

</div>

---

## Data

| | |
|---|---|
| Source | NASA Global Landslide Catalog |
| Raw | 11,033 rows × 31 columns 1988 to 2017 |
| Clean | 10,964 rows × 31 columns 2007 to Sept 2017 |
| Covers | 146 countries 30,595 recorded deaths |

The catalog is built from news reports so it shows where landslides get **reported** not where they actualy happen thats the whole story

---

## Cleaning

Each of us cleaned the columns our own story uses then one notebook runs all four in order

```
raw  11,033 × 31
 │  c1  structure + time      Waasila    → 10,964 × 21
 │  c2  location + income     Mehak      → 10,964 × 28
 │  c3  deaths + outliers     Hamza      → 10,964 × 30
 │  c4  categories            Ahmad      → 10,964 × 32
 │  pipeline drops event_description     → 10,964 × 31
clean  data/clean/master_clean.csv
```

Every step with its reason is in [`docs/cleaning_log.md`](docs/cleaning_log.md) and column names are in [`docs/schema.md`](docs/schema.md)

**Reduction** monthly aggregation (Waasila) spatial aggregation to countries + 20% stratified sample (Ahmad)

---

## Charts

| # | Chart | Owner | Tool |
|---|---|---|---|
| 1 | Month × region heatmap | Waasila | Power BI |
| 2 | Yearly records with the 2010 jump | Waasila | Power BI |
| 3 | Seasons across hemispheres + Pakistan | Waasila | Python |
| 4 | World map records vs deaths | Mehak | Tableau |
| 5 | Records vs deaths per country | Mehak | Tableau |
| 6 | Missing data rich vs other | Mehak | Python |
| 7 | Yearly deaths with Kedarnath toggle | Hamza | Tableau |
| 8 | Fatal share by setting and trigger | Hamza | Tableau |
| 9 | Outliers + Pakistan | Hamza | Python |
| 10 | Raw vs aggregated map | Ahmad | Power BI |
| 11 | Category × trigger treemap | Ahmad | Power BI |
| 12 | Stratified sample vs full data | Ahmad | Python |

### Dashboards

<table>
<tr>
<td width="50%"><b>Tableau</b> charts 4 5 7 8<br><img src="figures/final_dashboard_4_5_7_8.png"></td>
<td width="50%"><b>Power BI</b> charts 10 11<br><img src="figures/chart%2010%2011.png"></td>
</tr>
</table>

### A few highlights

<table>
<tr>
<td width="50%"><img src="figures/03_seasonality_small_multiples.png"><br><sub>3 seasons flip across the equator</sub></td>
<td width="50%"><img src="figures/04_world_map.png"><br><sub>4 where records are vs where people die</sub></td>
</tr>
<tr>
<td><img src="figures/07_kedarnath_toggle.png"><br><sub>7 one record changes the deadliest year</sub></td>
<td><img src="figures/09_outliers_pakistan.png"><br><sub>9 outliers and how Pakistans toll is built</sub></td>
</tr>
</table>

14 more findings from the exploration are in [`figures/eda`](figures/eda) and [`notebooks/00_eda.ipynb`](notebooks/00_eda.ipynb)

---

## What we found

- the US has the most records (3,560) but only 95 deaths while India and China have far fewer records and thousands of deaths
- the jump in 2010 is more news sources joining not more landslides
- seasons are real north peaks in Jul Aug south in Jan to Apr
- 21 extreme events hold almost half of all deaths and Kedarnath alone is 16%
- Pakistans toll is built from many smaller reports not one disaster

---

## Repo

```
data/raw            original NASA file never edited
data/clean          master_clean.csv + aggregated and sampled tables
src/cleaning        c1 to c4 one cleaning file each
notebooks           00 eda · 01 pipeline · 02 to 05 one per story
figures             every chart as png
tableau  powerbi    workbooks and reports
docs                cleaning log + schema
```

## Run it

```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_cleaning_pipeline.ipynb   # rebuilds master_clean.csv
```

<sub>Source NASA Global Landslide Catalog · colours are one colourblind safe palette used in every chart</sub>