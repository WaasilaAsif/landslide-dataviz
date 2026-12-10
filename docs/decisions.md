# Cleaning decisions

What the team chose and why. Every row matches what the cleaning code in `src/cleaning/` actually does.
Changes go through Waasila (owner of the cleaning pipeline).

| # | Decision | Options | Chosen | Owner | Reason |
|---|---|---|---|---|---|
| 1 | Year range | All years / 2007+ only | ✅ **2007+ only** (45 rows dropped) | Waasila | The catalog starts in 2007; the 45 earlier rows are scattered over 1988–2006 and would distort yearly charts |
| 2 | Rain triggers (`rain`, `downpour`, `continuous_rain`, `monsoon`) | Keep separate / merge into `rainfall` / merge but keep `monsoon` | ✅ **Merged into `rainfall`; monsoon reported separately where it matters** | Ahmad | Same physical trigger written several ways, so one `rainfall` group keeps charts comparable. Monsoon is fatal far more often (52.3%, n=111, vs 26.5% for other rain), so chart 8 and EDA finding 7 state it as a note instead of losing it |
| 3 | `mudslide` | Keep / merge into `landslide` | ✅ **Kept as its own category** (2,088 rows) | Ahmad | Not merged: we can't confirm from the data which ones are true mudflows, so we don't overwrite the source label |
| 4 | `unknown` / `other` / blank in categorical columns | Merge into one `unknown` / keep separate | ✅ **Blank → `unknown`; `other` kept separate** (101 blanks) | Ahmad | Blank and `unknown` both mean "not recorded". `other` means "recorded, but not in the list", which is different information |
| 5 | Missing `fatality_count` / `injury_count` | Leave as missing / fill 0 | ✅ **Left missing**, except when the news text says nobody died/was hurt (38 deaths, 154 injuries set to 0) | Hamza | Missing ≠ zero. Filling with 0 would claim "no deaths" without evidence |
| 6 | `admin_division_population == 0` | Treat as missing / keep | ✅ **0 → missing** | Mehak | A whole province can't have 0 people: 0 is a placeholder for "unknown" |
| 7 | Rows with no country (1,562 in raw) | Fill from lat/lon (reverse geocode) / drop | ✅ **Filled from lat/lon** (offline reverse geocoding) | Mehak | Dropping would remove mostly 2016–17 rows and push us near 10,000. Validated: the method agrees with the existing country on rows that already had one |
| 8 | 90 rows with `event_import_source == "test"` | Keep / drop | ✅ **Kept** | Waasila | Inspected: they are real, sourced events from 2007–2014; "test" is an import label, not fake data |
| 9 | Rows with the same date + lat + lon | Drop duplicates / keep | ✅ **Dropped 24** where the title also matches | Waasila | Same event entered twice under two IDs. Same place and day with a *different* title was kept (could be two separate slides) |
| 10 | Kedarnath 2013 (5,000 deaths) | Keep + flag / exclude / show both | ✅ **Kept + flagged** (`is_extreme`), shown with and without in chart 7 | Hamza | A real disaster (mainly a flood). Deleting it hides the truth; keeping it unflagged distorts every total. 21 records above 130 deaths are flagged by a log-IQR fence |
| 11 | "Rich" country group | Which countries? | ✅ **World Bank "High income" in the year of the landslide** | Mehak | An official, checkable definition instead of a hand-picked list; uses the classification for that year, so countries that changed group are handled correctly |
