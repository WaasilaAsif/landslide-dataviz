
"""
Owner: Muhammad Ahmad

Owns:
    landslide_category
    landslide_trigger
    landslide_size
    landslide_setting

Derived columns:
    trigger_group
    human_caused (nullable Boolean)

Proposed decisions pending team approval:
    #2, #3, #4 in docs/decisions.md.

Show value_counts() before and after every mapping.
Document cleaning operations in docs/cleaning_log.md.
"""

import pandas as pd


SOURCE_COLUMNS = (
    "landslide_category",
    "landslide_trigger",
    "landslide_size",
    "landslide_setting"
)

SIZE_LEVELS = (
    "small",
    "medium",
    "large",
    "very_large",
    "catastrophic"
)

HUMAN_TRIGGERS = (
    "mining",
    "construction",
    "dam_embankment_collapse",
    "leaking_pipe",
    "vibration"
)

UNDETERMINED_TRIGGERS = (
    "unknown",
    "other",
    "no_apparent_trigger"
)

TRIGGER_GROUP_MAP = {
    # Rainfall
    "rain": "rainfall",
    "downpour": "rainfall",
    "continuous_rain": "rainfall",
    "monsoon": "rainfall",

    # Tropical cyclone
    "tropical_cyclone": "tropical_cyclone",

    # Snow and ice
    "snowfall_snowmelt": "snow_ice",
    "freeze_thaw": "snow_ice",

    # Human activity
    "mining": "human_activity",
    "construction": "human_activity",
    "dam_embankment_collapse": "human_activity",
    "leaking_pipe": "human_activity",
    "vibration": "human_activity",

    # Geological activity
    "earthquake": "geological_activity",
    "volcano": "geological_activity",

    # Independent trigger groups
    "flooding": "flooding",
    "no_apparent_trigger": "no_apparent_trigger",
    "unknown": "unknown",
    "other": "other"
}


def clean_categories(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean categorical attributes and create derived features.

    Preserves original row order, row count, and unrelated
    columns. Does not modify the original DataFrame.
    """

    # Validate required input columns
    missing_columns = [
        column for column in SOURCE_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"C4 requires missing columns: {missing_columns}"
        )

    cleaned = df.copy()

    # --------------------------------------------------
    # C4.1 — Missing value standardization
    # --------------------------------------------------

    for column in SOURCE_COLUMNS:

        values = cleaned[column]

        missing = (
            values.isna()
            | values.astype("string")
                    .str.fullmatch(r"\s*", na=False)
        )

        if missing.any():

            # Support existing categorical columns
            if (
                isinstance(values.dtype, pd.CategoricalDtype)
                and "unknown" not in values.cat.categories
            ):
                values = values.cat.add_categories(["unknown"])

            cleaned[column] = values.mask(missing, "unknown")

    # Existing unknown and other labels remain unchanged.

    # --------------------------------------------------
    # C4.2 — Trigger grouping
    # --------------------------------------------------

    triggers = cleaned["landslide_trigger"]

    unsupported_triggers = triggers[
        ~triggers.isin(TRIGGER_GROUP_MAP)
    ].unique()

    if len(unsupported_triggers):
        raise ValueError(
            "Unsupported landslide triggers: "
            f"{unsupported_triggers.tolist()}"
        )

    cleaned["trigger_group"] = (
        triggers.map(TRIGGER_GROUP_MAP).astype("string")
    )

    # --------------------------------------------------
    # C4.3 — Landslide category treatment
    # --------------------------------------------------

    # Preserve mudslide as a separate classification.
    # Preserve all other existing valid categories.
    # No category consolidation is performed.

    # --------------------------------------------------
    # C4.4 — Ordinal landslide size
    # --------------------------------------------------

    size_categories = [*SIZE_LEVELS, "unknown"]

    sizes = cleaned["landslide_size"]

    unsupported_sizes = sizes[
        ~sizes.isin(size_categories)
    ].unique()

    if len(unsupported_sizes):
        raise ValueError(
            "Unsupported landslide sizes: "
            f"{unsupported_sizes.tolist()}"
        )

    cleaned["landslide_size"] = pd.Categorical(
        sizes,
        categories=size_categories,
        ordered=True
    )

    # Unknown is placed last for display purposes only.
    # It must be excluded from severity comparisons.

    # --------------------------------------------------
    # C4.5 — Human-caused feature engineering
    # --------------------------------------------------

    cleaned["human_caused"] = (
        triggers.isin(HUMAN_TRIGGERS).astype("boolean")
    )

    # Undetermined triggers cannot confidently be
    # classified as human-caused or non-human-caused.

    cleaned.loc[
        triggers.isin(UNDETERMINED_TRIGGERS),
        "human_caused"
    ] = pd.NA

    return cleaned
