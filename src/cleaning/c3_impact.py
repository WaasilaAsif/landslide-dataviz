"""Owner: Hamza
Owns: fatality_count, injury_count, fatal, is_extreme (decisions #5, #10).
Runs on the raw copy or inside 01_cleaning_pipeline. Needs event_description for step 3,
so it must run before that column is dropped (otherwise step 3 is skipped).
"""
import numpy as np
import pandas as pd

# Kedarnath event id
KEDAR = 4924

# text that clearly says nobody died / was hurt
NOKILL = (r"\b(?:no one|nobody|no-one)\s+(?:was\s+|were\s+)?(?:reported\s+)?(?:killed|hurt|injured|harmed)\b"
          r"|\bno (?:reported )?(?:injuries|deaths|fatalities|casualties)\b"
          r"|\bwithout (?:any )?(?:injuries|casualties)\b")
# text that clearly says nobody was hurt (no 'casualties' here)
NOHURT = (r"\b(?:no one|nobody|no-one)\s+(?:was\s+|were\s+)?(?:reported\s+)?(?:hurt|injured|harmed)\b"
          r"|\bno (?:reported )?injuries\b|\bwithout (?:any )?injuries\b")
# any death word, if found we don't touch the row
DEDWRD = r"\b(?:killed|dead|died|deaths?|bodies|body|fatal\w*|perished|missing|buried alive)\b"


def say(txt):
    print(f"[c3] {txt}")


def clean_impact(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    ded = "fatality_count"
    inj = "injury_count"

    # no negatives or decimals, then whole numbers with blanks allowed
    for c in (ded, inj):
        bad = (df[c] < 0).sum() + ((df[c] % 1) != 0).sum() - df[c].isna().sum()
        say(f"{c}: negative or decimal values = {bad}")
        df[c] = df[c].round().astype("Int64")

    # missing is not zero, so keeping it missing
    say(f"missing kept as missing (not 0): deaths NaN = {df[ded].isna().sum()}, injuries NaN = {df[inj].isna().sum()}")

    # fill 0 only when the news text says so
    if "event_description" in df.columns:
        txt = df["event_description"].fillna("").str.lower()
        safe = ~txt.str.contains(DEDWRD)
        fx1 = df[ded].isna() & txt.str.contains(NOKILL) & safe
        fx2 = df[inj].isna() & txt.str.contains(NOHURT) & safe
        df.loc[fx1, ded] = 0
        df.loc[fx2, inj] = 0
        say(f"text says nobody died -> deaths NaN to 0: {fx1.sum()} rows")
        say(f"text says nobody hurt -> injuries NaN to 0: {fx2.sum()} rows")
    else:
        say("event_description not found, text recovery skipped")

    # True = 1+ deaths, <NA> = unknown
    df["fatal"] = (df[ded] > 0).astype("boolean")
    say(f"fatal flag: {df['fatal'].value_counts(dropna=False).to_dict()}")

    # IQR on log scale, only events with deaths
    lg = np.log10(df.loc[df[ded] > 0, ded].astype(float))
    q1, q3 = lg.quantile([0.25, 0.75])
    lim = 10 ** (q3 + 1.5 * (q3 - q1))
    # flag only, nothing deleted
    df["is_extreme"] = (df[ded] > lim).fillna(False).astype(bool)
    say(f"log-IQR fence on fatal records = {lim:.0f} deaths -> {df['is_extreme'].sum()} extreme events (kept, only flagged)")

    if "event_id" in df.columns and (df["event_id"] == KEDAR).any():
        say(f"Kedarnath (event_id {KEDAR}) is_extreme = {bool(df.loc[df['event_id'] == KEDAR, 'is_extreme'].iloc[0])}")

    return df
