# Cleaning log

Fill in one row per step as you go. This becomes the cleaning section of the report. Add a screenshot of the before/after output for each step to `figures/cleaning/`.

| Step | What was done | Why | Rows before → after | Cols before → after | Screenshot |
|---|---|---|---|---|---|
| 0 | Load raw data | — | 11,033 | 31 | |
| 1 | Drop redundant columns | | | | |
| 2.1 | **Fixed Namibia's country code.** Namibia's code is "NA", but pandas reads the text "NA" as "missing". We put "NA" back for these 2 rows. | Otherwise Namibia looks like a country with no code, and maps/joins that use the code miss it. | 10,964 → 10,964 | 20 → 20 | figures/cleaning/c2_pipeline_log.png |
| 2.2 | **Made country names consistent.** "Myanmar [Burma]" → "Myanmar" (44 rows), "Czech Republic" → "Czechia" (1 row). | The same country written two ways would show up as two different countries in every chart. | 10,964 → 10,964 | 20 → 20 | figures/cleaning/c2_pipeline_log.png |
| 2.3 | **Filled in 1,551 missing countries using the latitude/longitude** (offline "reverse geocoding": find the nearest known place and take its country). Added a `country_source` column that says "original" or "reverse_geocoded" for every row. | Decision #7. Almost all missing countries are from 2016 (286 rows) and 2017 (all 1,245 rows). Without this, 2017 disappears from every country chart, and dropping the rows would take us below 10,000 rows. We tested the method on the 9,413 rows that already had a country: it agreed 99.11% of the time (84 differences, all near borders). Existing countries were never changed. | 10,964 → 10,964 | 20 → 21 | figures/cleaning/c2_missing_country_before_after.png |
| 2.4 | **Fixed 3 Fiji landslides** that the geocoder put in "Wallis & Futuna". | These points sit right next to the 180° date line, so the nearest-place lookup jumped to the wrong islands. | 10,964 → 10,964 | 21 → 21 | figures/cleaning/c2_pipeline_log.png |
| 2.5 | **Filled 1,626 missing province names (`admin_division_name`) from the coordinates and removed accents** from all province names. Added an `admin_source` column. | Accents made one province look like two (e.g. "Balochistān" and "Balochistan"), which would split Pakistan's provinces in Hamza's chart. Unique names went from 972 → 951. 39 rows stay empty: tiny islands with no province. | 10,964 → 10,964 | 21 → 22 | figures/cleaning/c2_pipeline_log.png |
| 2.6 | **Changed province population 0 → missing** (1,121 rows). | Decision #6. A province can't have 0 people; 0 here really means "not known". Missing population can't be rebuilt from coordinates, so 2,672 rows stay empty on purpose. | 10,964 → 10,964 | 22 → 22 | figures/cleaning/c2_pipeline_log.png |
| 2.7 | **Turned location accuracy into an ordered scale and a number.** `location_accuracy` is now ordered (exact < 1km < 5km … < 250km), and a new column `location_accuracy_km` holds the number (exact = 0, unknown = empty, 544 rows). | So charts can sort and compare how precise each location is, instead of treating "5km" and "50km" as unrelated words. | 10,964 → 10,964 | 22 → 23 | figures/cleaning/c2_pipeline_log.png |
| 2.8 | **Added `country_iso3` (3-letter country code, e.g. PAK) and `continent`.** | Map tools (Plotly, Tableau) recognise ISO codes far more reliably than names, and region charts need a continent. 0 rows missing. | 10,964 → 10,964 | 23 → 25 | figures/cleaning/c2_pipeline_log.png |
| 2.9 | **Added `income_group` and `country_group` (rich / other).** `income_group` is the World Bank income level of the country *in the year of each landslide*. `country_group` = "rich" if that level is "High income", otherwise "other". | Decision #11. Gives the whole team one official definition of "rich" instead of our own opinion. We use the year of each landslide because countries changed level during 2007–2017 (China moved up in 2010, Chile in 2012, Bangladesh in 2014). Source file: `data/raw/OGHIST.xlsx`. Result: 4,843 rich, 6,121 other, every row matched. | 10,964 → 10,964 | 25 → 27 | figures/cleaning/c2_pipeline_log.png |
| 3.1 | **Kept missing deaths and injuries as missing, not 0** (Hamza, `c3_impact.py`). 1,346 records have no death count and 5,516 have no injury count; they stay empty. | Decision #5. "Not reported" is not the same as "nobody died". Turning blanks into 0 would make landslides look safer than the data can prove. | 10,964 → 10,964 | 27 → 27 | figures/cleaning/22-missing-not-zero.png |
| 3.2 | **Made deaths and injuries whole numbers** (checked for negatives and decimals first; none found). | Counts of people can't be negative or fractions. Whole numbers that still allow blanks keep the missing values intact. | 10,964 → 10,964 | 27 → 27 | figures/cleaning/23-type-fix.png |
| 3.3 | **Filled 0 only where the news text clearly says nobody died or was hurt.** 38 death counts and 154 injury counts went from missing to 0. Rows that also mention a death word (killed, dead, missing, buried …) were never touched. | The text is the only evidence we have. We only act when it says "no one was hurt" or "no injuries" in plain words, so we don't guess. | 10,964 → 10,964 | 27 → 27 | figures/cleaning/24-text-recovery.png |
| 3.4 | **Added `fatal`** = true if 1 or more deaths, false if 0, empty if deaths unknown. Result: 2,432 fatal, 7,186 not fatal, 1,346 unknown. | Decision #5. Lets every chart ask "how often does a landslide kill?" without counting unknown rows as safe. | 10,964 → 10,964 | 27 → 28 | figures/cleaning/26-fatal-flag.png |
| 3.5 | **Added `is_extreme`** to flag very deadly landslides, using the outlier fence (IQR rule) on a log scale, on fatal records only. The fence is about 130 deaths, which flags 21 records (13,959 of the 30,595 recorded deaths, 45.6%). Nothing was deleted. | Decision #10. Deaths are very skewed, so a normal fence would flag far too many. Flagging instead of removing keeps the real disasters in the data and lets charts show them with or without. | 10,964 → 10,964 | 28 → 29 | figures/cleaning/28-outlier-log-chart.png, figures/cleaning/29-extreme-list.png |
| 3.6 | **Checked the biggest record, Kedarnath (event_id 4924, 5,000 deaths).** It is flagged `is_extreme` and kept. It alone is 16.3% of all recorded deaths and decides which year is deadliest (2013). | One record shouldn't change the story without us knowing. Chart 7 has a switch to show 2013 with and without it. | 10,964 → 10,964 | 29 → 29 | figures/cleaning/30-kedarnath.png |





### Step 2 explained (Mehak,`src/cleaning/c2_location.py`)

**In one line:** Step 2 makes sure every landslide has a country, a clean province name, and a clear "rich or other" label, without deleting a single row.

**The main problem:** 1,551 landslides had no country at all. Almost all of them were from 2016 and 2017 (every single 2017 record). Every chart that groups by country would have quietly lost 2017, and our story about *where* landslides are recorded would have been wrong.

**How we fixed it:** every row has latitude and longitude, so we looked up which country each point falls in, using an offline place database (no internet, no API key). To check it works, we ran the same lookup on rows that already had a country and compared: it matched 99.11% of the time. The few mismatches are points right on a border. We only filled empty countries; we never changed one that was already there. The `country_source` column shows which rows were filled, so anyone can filter them out to double-check.

**Smaller fixes:** Namibia's code "NA" was being read as missing; two countries were spelled two ways; three Fiji points landed on the wrong side of the date line; province names with accents were counted twice; and population "0" (meaning unknown) was turned into a proper missing value.

**What "rich" means (decision #11):** a country counts as "rich" if the World Bank classed it as *High income* in the same year as the landslide. We used the historical list because countries move between groups: for example, Nepal was "Low income" for the whole 2007–2017 period even though it's "Lower middle" today. Using today's list would have put Nepal's 500+ landslides in the wrong group.

**What we did NOT do:** no rows were dropped (10,964 in, 10,964 out). The gazetteer columns weren't filled because Step 1 removes them as redundant.

**New columns for everyone to use:** `country_group`, `income_group`, `continent`, `country_iso3`, `location_accuracy_km`, `country_source`, `admin_source`.


### Step 3 explained (Hamza, `src/cleaning/c3_impact.py`)

**In one line:** Step 3 cleans the death and injury counts without deleting any row and without inventing numbers.

**The main problem:** 1,346 landslides have no death count. If those were treated as 0, landslides would look much safer than the data shows. So they stay missing, and the new `fatal` column keeps "unknown" separate from "no deaths".

**Text recovery:** for a few rows the news text says plainly that no one died or was hurt. Only there did we set the count to 0 (38 death counts, 154 injury counts). Any row whose text also mentions a death word was left alone.

**Outliers:** deaths are very skewed (most records are 0 to a few, a few are in the thousands). We used the IQR fence on a log scale, only on records with deaths. The fence is about 130 deaths and flags 21 records, which are `is_extreme`. They are flagged, not removed.

**What we did NOT do:** no rows were dropped (10,964 in, 10,964 out), and no missing count was filled by guessing.

**New columns for everyone to use:** `fatal`, `is_extreme`.
