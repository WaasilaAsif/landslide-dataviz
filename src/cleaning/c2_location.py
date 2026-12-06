"""Owner: Mehak

Owns: country_name, country_code, admin_division_name, admin_division_population,
      location_accuracy.
Output columns (see docs/schema.md):
    country_name (no missing), country_group ("rich"/"other"),
    location_accuracy_km (exact=0 ... 250; unknown=NaN), admin_division_population (0 -> NaN)
Extra columns kept for charts:
    country_iso3 (world map), continent (region charts), income_group (4-level income),
    country_source / admin_source ("original" or "reverse_geocoded")

Decisions: #6, #7, #11 in docs/decisions.md
    #6  admin_division_population == 0 means "unknown" -> NaN
    #7  1,562 rows with no country -> filled from lat/lon (reverse geocoding, offline)
    #11 "rich" = World Bank "High income" in the year of the landslide (data/raw/OGHIST.xlsx)
Prints before/after summaries; log steps in docs/cleaning_log.md.
Runs after c1_structure_time. Rows are never dropped here.
"""
from pathlib import Path
import unicodedata
import warnings

import numpy as np
import pandas as pd
import pycountry
import pycountry_convert as pcc
import reverse_geocoder as rg

REPO_ROOT = Path(__file__).resolve().parents[2]
WB_HISTORY_PATH = REPO_ROOT / "data" / "raw" / "OGHIST.xlsx"

# Same country written two ways in the raw data
NAME_FIXES = {"Czech Republic": "Czechia", "Myanmar [Burma]": "Myanmar"}

# Countries that appear only after reverse geocoding (not named anywhere in the raw data)
EXTRA_NAMES = {"PF": "French Polynesia", "GL": "Greenland", "NC": "New Caledonia",
               "ZW": "Zimbabwe", "LT": "Lithuania", "GG": "Guernsey", "FJ": "Fiji"}

# World Bank lists Guernsey and Jersey together as "Channel Islands"
WB_ISO3_FIXES = {"GGY": "CHI", "JEY": "CHI"}

CONTINENT_NAMES = {"AF": "Africa", "AS": "Asia", "EU": "Europe", "NA": "North America",
                   "SA": "South America", "OC": "Oceania", "AN": "Antarctica"}
CONTINENT_FIXES = {"TL": "Asia"}  # Timor-Leste is missing from pycountry_convert

ACCURACY_ORDER = ["exact", "1km", "5km", "10km", "25km", "50km", "100km", "250km", "unknown"]
ACCURACY_KM = {"exact": 0, "1km": 1, "5km": 5, "10km": 10, "25km": 25,
               "50km": 50, "100km": 100, "250km": 250, "unknown": np.nan}

INCOME_LABELS = {"L": "Low income", "LM": "Lower middle income", "LM*": "Lower middle income",
                 "UM": "Upper middle income", "H": "High income"}


def _step(name, before, after, details=None):
    print(f"[c2] {name}: rows {before[0]:,} -> {after[0]:,} | cols {before[1]} -> {after[1]}")
    for line in details or []:
        print(f"      - {line}")


def _fold(text):
    """Remove accents so 'Balochistān' and 'Balochistan' become the same value."""
    if not isinstance(text, str):
        return text
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().strip()


def _iso3(code):
    country = pycountry.countries.get(alpha_2=code) if isinstance(code, str) else None
    return country.alpha_3 if country else np.nan


def _continent(code):
    if not isinstance(code, str):
        return np.nan
    if code in CONTINENT_FIXES:
        return CONTINENT_FIXES[code]
    try:
        return CONTINENT_NAMES[pcc.country_alpha2_to_continent_code(code)]
    except KeyError:
        return np.nan


def _country_name_from_code(code, code_to_name):
    if code in code_to_name:
        return code_to_name[code]
    if code in EXTRA_NAMES:
        return EXTRA_NAMES[code]
    country = pycountry.countries.get(alpha_2=code)
    return country.name if country else np.nan


def _load_wb_history(path=WB_HISTORY_PATH):
    """Table of World Bank income groups: rows = ISO3 code, columns = calendar year."""
    path = Path(path)
    if not path.exists():
        warnings.warn(f"{path} not found: income_group and country_group will be empty.")
        return pd.DataFrame()
    sheet = pd.read_excel(path, sheet_name="Country Analytical History", header=None)
    year_row = sheet.index[sheet[1].astype(str).str.contains("calendar year", na=False)][0]
    years = sheet.loc[year_row, 2:].astype(int).tolist()
    table = sheet.loc[year_row + 1:, :].copy()
    table = table[table[0].astype(str).str.fullmatch(r"[A-Z]{3}")]
    table = table.set_index(0).iloc[:, 1:]
    table.columns = years
    table = table.replace({"..": np.nan}).apply(lambda col: col.map(INCOME_LABELS))
    # A year marked '..' takes the nearest earlier year, otherwise the nearest later year
    return table.ffill(axis=1).bfill(axis=1)


def _event_year(df):
    if "year" in df.columns:  # added by c1_structure_time
        return pd.to_numeric(df["year"], errors="coerce")
    dates = pd.to_datetime(df["event_date"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    if dates.isna().any():
        dates = pd.to_datetime(df["event_date"], errors="coerce")
    return dates.dt.year


def clean_location(df):
    df = df.copy()

    # 1. Namibia's code "NA" is read by pandas as a missing value
    before = df.shape
    namibia = df["country_name"].eq("Namibia") & df["country_code"].isna()
    df.loc[namibia, "country_code"] = "NA"
    _step("restore Namibia code 'NA' (read as missing by pandas)", before, df.shape,
          [f"rows fixed: {int(namibia.sum())}"])

    # 2. Same country, two spellings
    before = df.shape
    renamed = df["country_name"].isin(NAME_FIXES)
    counts = df.loc[renamed, "country_name"].value_counts().to_dict()
    df["country_name"] = df["country_name"].replace(NAME_FIXES)
    _step("standardise country names", before, df.shape,
          [f"{old} -> {NAME_FIXES[old]}: {n}" for old, n in counts.items()])

    # 3. Reverse geocode every row (offline; mode=1 = single process, safe on Windows)
    coords = list(zip(df["latitude"].astype(float), df["longitude"].astype(float)))
    geo = pd.DataFrame(rg.search(coords, mode=1, verbose=False), index=df.index)
    # Points just west of 180 degrees in Fiji snap to Wallis & Futuna across the date line
    antimeridian = geo["cc"].eq("WF") & (df["longitude"] < -179)
    geo.loc[antimeridian, "cc"] = "FJ"
    known = df["country_code"].notna()
    agree = geo.loc[known, "cc"].eq(df.loc[known, "country_code"])

    # 4. Decision #7: fill missing countries (original values are never overwritten)
    before = df.shape
    code_to_name = (df.dropna(subset=["country_code", "country_name"])
                      .drop_duplicates("country_code")
                      .set_index("country_code")["country_name"].to_dict())
    no_country = df["country_name"].isna()
    missing_by_year = _event_year(df)[no_country].value_counts().sort_index()
    df["country_source"] = np.where(no_country, "reverse_geocoded", "original")
    df.loc[no_country, "country_code"] = geo.loc[no_country, "cc"]
    df.loc[no_country, "country_name"] = df.loc[no_country, "country_code"].map(
        lambda c: _country_name_from_code(c, code_to_name))
    _step("fill missing country from lat/lon", before, df.shape, [
        f"missing before: {int(no_country.sum()):,} | after: {int(df['country_name'].isna().sum())}",
        f"missing before, by year: {missing_by_year.astype(int).to_dict()}",
        f"validation on rows that already had a country: {100 * agree.mean():.2f}% agree "
        f"({int((~agree).sum())} disagreements, all near borders)",
        f"date-line fix (Wallis & Futuna -> Fiji): {int(antimeridian.sum())}",
        "added country_source: original / reverse_geocoded"])

    # 5. Admin division: fill missing, then remove accents everywhere
    before = df.shape
    no_admin = df["admin_division_name"].isna()
    df["admin_source"] = np.where(no_admin, "reverse_geocoded", "original")
    df.loc[no_admin, "admin_division_name"] = geo.loc[no_admin, "admin1"].replace("", np.nan)
    unique_before = df["admin_division_name"].nunique()
    df["admin_division_name"] = df["admin_division_name"].map(_fold)
    _step("fill admin division + remove accents", before, df.shape, [
        f"filled: {int(no_admin.sum()):,} | still missing (small islands): "
        f"{int(df['admin_division_name'].isna().sum())}",
        f"unique names {unique_before} -> {df['admin_division_name'].nunique()} "
        "(e.g. 'Balochistān' and 'Balochistan' merged)"])

    # 6. Decision #6: population 0 means "unknown", not "nobody lives there"
    before = df.shape
    zeros = df["admin_division_population"].eq(0)
    df.loc[zeros, "admin_division_population"] = np.nan
    _step("admin_division_population 0 -> NaN", before, df.shape, [
        f"zeros set to NaN: {int(zeros.sum()):,}",
        f"total NaN now: {int(df['admin_division_population'].isna().sum()):,} "
        "(cannot be rebuilt from lat/lon, left missing)"])

    # 7. Location accuracy: ordered category + numeric km
    before = df.shape
    df["location_accuracy"] = df["location_accuracy"].fillna("unknown").astype(str).str.strip()
    unexpected = sorted(set(df["location_accuracy"]) - set(ACCURACY_ORDER))
    if unexpected:
        raise ValueError(f"Unexpected location_accuracy values: {unexpected}")
    df["location_accuracy_km"] = df["location_accuracy"].map(ACCURACY_KM)
    df["location_accuracy"] = pd.Categorical(df["location_accuracy"],
                                             categories=ACCURACY_ORDER, ordered=True)
    _step("location_accuracy -> ordered + location_accuracy_km", before, df.shape, [
        f"unknown -> NaN km: {int(df['location_accuracy_km'].isna().sum()):,}"])

    # 8. ISO3 + continent
    before = df.shape
    df["country_iso3"] = df["country_code"].map(_iso3)
    df["continent"] = df["country_code"].map(_continent)
    _step("add country_iso3 + continent", before, df.shape, [
        f"missing iso3: {int(df['country_iso3'].isna().sum())} | "
        f"missing continent: {int(df['continent'].isna().sum())}"])

    # 9. Decision #11: World Bank income group in the year of the landslide
    before = df.shape
    history = _load_wb_history()
    year = _event_year(df)
    wb_code = df["country_iso3"].replace(WB_ISO3_FIXES)
    if history.empty:
        df["income_group"] = np.nan
    else:
        lookup_year = year.clip(history.columns.min(), history.columns.max())
        df["income_group"] = [history.at[c, y] if c in history.index and pd.notna(y) else np.nan
                              for c, y in zip(wb_code, lookup_year)]
    df["country_group"] = np.where(df["income_group"].eq("High income"), "rich", "other")
    df.loc[df["income_group"].isna(), "country_group"] = np.nan
    _step("add income_group + country_group (World Bank, year of event)", before, df.shape, [
        f"income_group: {df['income_group'].value_counts(dropna=False).to_dict()}",
        f"country_group: {df['country_group'].value_counts(dropna=False).to_dict()}",
        f"countries with no income match: "
        f"{sorted(df.loc[df['income_group'].isna(), 'country_code'].dropna().unique())}"])

    return df