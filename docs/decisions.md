# Cleaning decisions (agree on these BEFORE cleaning)

Mark each as ✅ agreed / ❓ open. Changes after cleaning starts go through the owner of `01_base_cleaning.ipynb`.

| # | Decision | Options | Chosen | Reason |
|---|---|---|---|---|
| 1 | Year range | All years / 2007+ only | | Before 2007: ~47 scattered rows, the catalog starts in 2007 |
| 2 | Rain triggers (`rain`, `downpour`, `continuous_rain`, `monsoon`) | Keep separate / merge into `rainfall` / merge but keep `monsoon` | | |
| 3 | `mudslide` | Keep / merge into `landslide` | | Mostly a media word, not a geological class |
| 4 | `unknown` / `other` / NaN in categorical columns | Merge into one `unknown` / keep separate | | |
| 5 | Missing `fatality_count` / `injury_count` | Leave as missing / fill 0 | | Missing ≠ zero |
| 6 | `admin_division_population == 0` | Treat as missing / keep | | |
| 7 | 1,562 rows with no country | Fill from lat/lon (reverse geocode) / drop | | Dropping risks going below 10,000 rows |
| 8 | 90 rows with `event_import_source == "test"` | Keep / drop | | Inspect first: the ones checked look like real events |
| 9 | ~33 rows with the same date + lat + lon | Drop duplicates / keep | | Inspect first |
| 10 | Kedarnath 2013 (5,000 deaths) | Keep + flag / exclude / show both | | Real event but mainly a flood; figures in description vary |
| 11 | "Rich" country group for comparison | Which countries? | | Must be defined once and used by everyone |
