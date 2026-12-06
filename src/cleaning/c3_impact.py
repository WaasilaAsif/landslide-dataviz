"""Owner: Member 3

Owns: fatality_count, injury_count, outlier flags.
Output columns (see docs/schema.md):
    fatality_count (NaN kept as unknown), injury_count (NaN kept),
    fatal (bool, deaths > 0; NaN if unknown), is_extreme (bool flag, e.g. Kedarnath)

Decisions: #5, #10 in docs/decisions.md
Print before/after summaries; log steps in docs/cleaning_log.md.
"""
import pandas as pd


def clean_impact(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # TODO: missing != zero
    # TODO: fatal flag
    # TODO: outlier detection + is_extreme flag (justify the threshold)
    return df
