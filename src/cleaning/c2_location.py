"""
c2_location.py - Location cleaning (owner: Mehak)

Columns this file owns:
    latitude, longitude, country_name, country_code, admin_division_name,
    admin_division_population, gazeteer_closest_point, gazeteer_distance,
    location_accuracy

Columns this file adds:
    country_iso3, continent, hemisphere, income_group, is_high_income,
    location_accuracy_km, country_source, admin_source, gazetteer_source

No other column is touched. Rows are never dropped here.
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


def _fold(text):
    """Remove accents so 'Balochistān' and 'Balochistan' become the same value."""
    if not isinstance(text, str):
        return text
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().strip()


def _haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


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


INCOME_LABELS = {"L": "Low income", "LM": "Lower middle income", "LM*": "Lower middle income",
                 "UM": "Upper middle income", "H": "High income"}


def _load_wb_history(path=WB_HISTORY_PATH):
    """Table of World Bank income groups: rows = ISO3 code, columns = calendar year."""
    path = Path(path)
    if not path.exists():
        warnings.warn(f"{path} not found: income_group will be empty.")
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


def clean_location(df, verbose=True):
    df = df.copy()
    log = {"rows": len(df)}

    # 1. Namibia's code "NA" is read by pandas as a missing value
    namibia = df["country_name"].eq("Namibia") & df["country_code"].isna()
    df.loc[namibia, "country_code"] = "NA"
    log["namibia_code_restored"] = int(namibia.sum())

    # 2. Same country, two spellings
    log["country_names_standardised"] = int(df["country_name"].isin(NAME_FIXES).sum())
    df["country_name"] = df["country_name"].replace(NAME_FIXES)

    # 3. Reverse geocode every row (mode=1: single process, safe on Windows)
    coords = list(zip(df["latitude"].astype(float), df["longitude"].astype(float)))
    geo = pd.DataFrame(rg.search(coords, mode=1, verbose=False), index=df.index)
    geo["lat"] = geo["lat"].astype(float)
    geo["lon"] = geo["lon"].astype(float)

    # Points just west of 180 degrees in Fiji snap to Wallis & Futuna across the date line
    antimeridian = geo["cc"].eq("WF") & (df["longitude"] < -179)
    geo.loc[antimeridian, "cc"] = "FJ"
    log["antimeridian_fixed_to_fiji"] = int(antimeridian.sum())

    # Validation: how often does the geocoder agree with countries already in the data?
    known = df["country_code"].notna()
    agree = geo.loc[known, "cc"].eq(df.loc[known, "country_code"])
    log["geocoder_agreement_pct"] = round(100 * agree.mean(), 2)
    log["geocoder_disagreements"] = int((~agree).sum())

    # 4. Fill missing countries (original values are never overwritten)
    code_to_name = (df.dropna(subset=["country_code", "country_name"])
                      .drop_duplicates("country_code")
                      .set_index("country_code")["country_name"].to_dict())
    no_country = df["country_name"].isna()
    df["country_source"] = np.where(no_country, "reverse_geocoded", "original")
    df.loc[no_country, "country_code"] = geo.loc[no_country, "cc"]
    df.loc[no_country, "country_name"] = df.loc[no_country, "country_code"].map(
        lambda c: _country_name_from_code(c, code_to_name))
    log["countries_filled"] = int(no_country.sum())

    # 5. Admin division: fill missing, then remove accents everywhere
    no_admin = df["admin_division_name"].isna()
    df["admin_source"] = np.where(no_admin, "reverse_geocoded", "original")
    df.loc[no_admin, "admin_division_name"] = geo.loc[no_admin, "admin1"].replace("", np.nan)
    before = df["admin_division_name"].nunique()
    df["admin_division_name"] = df["admin_division_name"].map(_fold)
    log["admin_filled"] = int(no_admin.sum())
    log["admin_unique_before_after_fold"] = (before, df["admin_division_name"].nunique())

    # 6. Gazetteer: GLC used the same GeoNames places, so fill from the geocoder's nearest place
    dist = _haversine_km(df["latitude"], df["longitude"], geo["lat"], geo["lon"])
    no_dist = df["gazeteer_distance"].isna()
    no_point = df["gazeteer_closest_point"].isna()
    df["gazetteer_source"] = np.where(no_dist | no_point, "reverse_geocoded", "original")
    df.loc[no_dist, "gazeteer_distance"] = dist[no_dist].round(5)
    df.loc[no_point, "gazeteer_closest_point"] = geo.loc[no_point, "name"]
    df["gazeteer_closest_point"] = df["gazeteer_closest_point"].map(_fold)
    log["gazetteer_distance_filled"] = int(no_dist.sum())
    log["gazetteer_point_filled"] = int(no_point.sum())
    # admin_division_population cannot be rebuilt from coordinates: left missing on purpose
    log["admin_population_still_missing"] = int(df["admin_division_population"].isna().sum())

    # 7. Location accuracy: ordered category + numeric km
    df["location_accuracy"] = df["location_accuracy"].fillna("unknown").astype(str).str.strip()
    unexpected = sorted(set(df["location_accuracy"]) - set(ACCURACY_ORDER))
    if unexpected:
        raise ValueError(f"Unexpected location_accuracy values: {unexpected}")
    df["location_accuracy_km"] = df["location_accuracy"].map(ACCURACY_KM)
    df["location_accuracy"] = pd.Categorical(df["location_accuracy"],
                                             categories=ACCURACY_ORDER, ordered=True)

    # 8. ISO3, continent, hemisphere, World Bank income group (historical)
    df["country_iso3"] = df["country_code"].map(_iso3)
    df["continent"] = df["country_code"].map(_continent)
    df["hemisphere"] = np.where(df["latitude"] >= 0, "Northern", "Southern")
    # World Bank income group of the country in the year the landslide happened
    history = _load_wb_history()
    event_year = pd.to_datetime(df["event_date"], format="%m/%d/%Y %I:%M:%S %p",
                                errors="coerce").dt.year
    if event_year.isna().any():  # event_date already converted by another cleaning step
        event_year = pd.to_datetime(df["event_date"], errors="coerce").dt.year
    wb_code = df["country_iso3"].replace(WB_ISO3_FIXES)
    if history.empty:
        df["income_group"] = np.nan
    else:
        year_for_lookup = event_year.clip(history.columns.min(), history.columns.max())
        df["income_group"] = [history.at[c, y] if c in history.index and pd.notna(y) else np.nan
                              for c, y in zip(wb_code, year_for_lookup)]
    df["is_high_income"] = (df["income_group"].eq("High income")
                            .where(df["income_group"].notna()).astype("boolean"))
    log["income_year_missing"] = int(event_year.isna().sum())

    # 9. Final checks
    log["missing_after"] = {c: int(df[c].isna().sum()) for c in
                            ["country_name", "country_code", "country_iso3", "continent",
                             "income_group", "admin_division_name", "gazeteer_distance"]}
    log["no_iso3_codes"] = sorted(df.loc[df["country_iso3"].isna(), "country_code"].dropna().unique())
    log["no_continent_codes"] = sorted(df.loc[df["continent"].isna(), "country_code"].dropna().unique())
    log["no_income_codes"] = sorted(df.loc[df["income_group"].isna(), "country_code"].dropna().unique())

    if verbose:
        print("=== c2_location cleaning log ===")
        for key, value in log.items():
            print(f"{key}: {value}")
    df.attrs["c2_location_log"] = log
    return df

"""
- All 1,562 missing countries filled from lat/long (99.11% accurate when tested on rows that already had a country). 2017 is no longer empty.
- Added columns: country_iso3, continent, hemisphere, income_group, is_high_income, location_accuracy_km + source flags
- income_group = World Bank income group of the country IN THE YEAR of the landslide (file: data/raw/OGHIST.xlsx)
- Please run: pip install -r requirements.txt (4 new libraries)

Key finding for the narrative:
High-income countries = 44% of recorded landslides but only 4% of them killed someone.
Low-income countries = every 2nd recorded landslide killed someone.
The poorer the country, the fewer small landslides recorded and the more blanks in the data.
"""