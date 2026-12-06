"""Owner: Waasila

Owns: redundant column drops, duplicates, `test` rows, dates.
Input:  raw DataFrame (31 columns)
Output columns this function must create/guarantee (see docs/schema.md):
    event_date (datetime), year (int), month (int), hemisphere ("N"/"S")

Rules:
- Only touch the columns you own. Never drop rows another owner might need
  without agreeing in docs/decisions.md.
- Print a before/after summary for every step (shape, value_counts) so the
  pipeline notebook output doubles as report screenshots.
- Log every step in docs/cleaning_log.md.
"""
import pandas as pd


def clean_structure_time(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # TODO: drop redundant / derivable columns (decision log)
    # TODO: parse event_date, apply year range (decision #1)
    # TODO: duplicates and `test` rows (decisions #8, #9)
    # TODO: year, month, hemisphere
    return df
