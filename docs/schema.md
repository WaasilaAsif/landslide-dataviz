# master_clean.csv schema (the contract)

Agree on this FIRST (15 min). Everyone writes charts against these exact names,
so charts work the moment the owner's cleaning lands. Don't rename without telling the group.

| Column | Type | Allowed values / notes | Owner |
|---|---|---|---|
| event_id | int | unique | Waasila |
| event_date | datetime | 2007+ | Waasila |
| year | int | | Waasila |
| month | int | 1–12 | Waasila |
| hemisphere | str | N, S | Waasila |
| latitude, longitude | float | unchanged | Waasila |
| country_name | str | no missing | Mehak |
| country_group | str | rich, other | Mehak |
| location_accuracy_km | float / ordered | exact=0 … 250; unknown=NaN | Mehak |
| admin_division_population | float | 0 → NaN | Mehak |
| fatality_count | float | NaN = unknown (not 0) | Hamza |
| injury_count | float | NaN = unknown | Hamza |
| fatal | bool | deaths > 0 | Hamza |
| is_extreme | bool | e.g. Kedarnath | Hamza |
| landslide_category | str | agreed list | Ahmad |
| trigger_group | str | agreed list | Ahmad |
| landslide_size | ordered | small < medium < large < very_large < catastrophic; unknown | Ahmad |
| landslide_setting | str | agreed list | Ahmad |
| human_caused | bool | mining, construction, dam, pipe, vibration | Ahmad |
| source_name | str | kept for bias analysis | Waasila |
