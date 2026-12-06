"""Owner: Member 2

Owns: country_name, country_code, location_accuracy, admin_division_population.
Output columns (see docs/schema.md):
    country_name (no missing), country_group ("rich"/"other"),
    location_accuracy_km (ordinal / numeric), admin_division_population (0 -> NaN)

Decisions: #6, #7, #11 in docs/decisions.md
Print before/after summaries; log steps in docs/cleaning_log.md.
"""
import pandas as pd


def clean_location(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # TODO: fill missing country from latitude/longitude
    # TODO: country_group
    # TODO: location_accuracy -> ordered category or km number
    # TODO: population zeros
    return df
