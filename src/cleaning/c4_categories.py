"""Owner: Ahmad

Owns: landslide_category, landslide_trigger, landslide_size, landslide_setting.
Output columns (see docs/schema.md):
    landslide_category, trigger_group, landslide_size (ordered category),
    landslide_setting, human_caused (bool)

Decisions: #2, #3, #4 in docs/decisions.md
Show value_counts() before and after every mapping; log in docs/cleaning_log.md.
"""
import pandas as pd


def clean_categories(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # TODO: unknown / other / NaN
    # TODO: trigger_group mapping
    # TODO: mudslide decision
    # TODO: size as ordered category
    # TODO: human_caused flag
    return df
