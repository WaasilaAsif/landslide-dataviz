# Only drops columns that are clearly redundant or database metadata.
# Location columns (country_code, admin_division_name, ...) are left for Mehak's step.
# event_description is kept here: Hamza's c3 reads it to recover 'nobody died' zeros.
# The pipeline drops it after c3 (see 01_cleaning_pipeline.ipynb).

import pandas as pd

MIN_YEAR = 2007  # decision #1: catalog starts in 2007; earlier rows are scattered

# column -> reason (printed, and copy these into docs/cleaning_log.md)
DROP_COLUMNS = {
    "event_time": "100% empty",
    "event_import_id": "same as event_id in ~9.5k rows; internal import key",
    "event_import_source": "import metadata; only used to inspect `test` rows",
    "location_description": "duplicates event_title in ~85% of rows",
    "source_link": "URL; source_name kept for bias analysis",
    "photo_link": "86% empty, not analysable",
    "notes": "97% empty",
    "storm_name": "95% empty; storms already captured by trigger = tropical_cyclone",
    "submitted_date": "database metadata, not about the event",
    "created_date": "database metadata, not about the event",
    "last_edited_date": "database metadata, single value",
    "gazeteer_closest_point": "derived from lat/lon by a gazetteer lookup",
    "gazeteer_distance": "derived from lat/lon by a gazetteer lookup",
}

DATE_FORMAT = "%m/%d/%Y %I:%M:%S %p"
DUPLICATE_KEYS = ["event_date", "latitude", "longitude", "_title_norm"]


def _step(name, before, after):
    print(f"[c1] {name}: rows {before[0]:,} -> {after[0]:,} | cols {before[1]} -> {after[1]}")


def clean_structure_time(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Inspect `test` rows BEFORE dropping event_import_source
    n_test = (df["event_import_source"] == "test").sum()
    print(f"[c1] `test` rows: {n_test} — kept (they are real, sourced events from 2007–2014; "
          "the label is an import artefact)")

    # 2. Drop redundant / derivable columns
    before = df.shape
    to_drop = [c for c in DROP_COLUMNS if c in df.columns]
    df = df.drop(columns=to_drop)
    _step("drop redundant columns", before, df.shape)
    for c in to_drop:
        print(f"      - {c}: {DROP_COLUMNS[c]}")

    # 3. Parse dates
    before = df.shape
    df["event_date"] = pd.to_datetime(df["event_date"], format=DATE_FORMAT, errors="coerce")
    n_bad = df["event_date"].isna().sum()
    print(f"[c1] unparseable dates: {n_bad}")
    df = df.dropna(subset=["event_date"])
    _step("parse dates", before, df.shape)

    # 4. Year range
    before = df.shape
    dropped_years = df.loc[df["event_date"].dt.year < MIN_YEAR, "event_date"].dt.year.value_counts().sort_index()
    df = df[df["event_date"].dt.year >= MIN_YEAR]
    _step(f"keep {MIN_YEAR}+", before, df.shape)
    print(f"      dropped years: {dropped_years.to_dict()}")

    # 5. Duplicates: same date + coordinates + title (normalised) = same event entered twice.
    #    Same place/day with a DIFFERENT title is kept (could be separate slides).
    before = df.shape
    df["_title_norm"] = df["event_title"].fillna("").str.strip().str.lower()
    dup_mask = df.duplicated(subset=DUPLICATE_KEYS, keep="first")
    print(f"[c1] duplicate events (date + lat + lon + title): {dup_mask.sum()}")
    df = df[~dup_mask].drop(columns="_title_norm")
    _step("drop duplicates", before, df.shape)

    # 6. Derived time columns
    df["year"] = df["event_date"].dt.year.astype(int)
    df["month"] = df["event_date"].dt.month.astype(int)
    df["hemisphere"] = df["latitude"].ge(0).map({True: "N", False: "S"})
    print(f"[c1] added year, month, hemisphere | hemisphere counts: {df['hemisphere'].value_counts().to_dict()}")

    df = df.reset_index(drop=True)
    return df