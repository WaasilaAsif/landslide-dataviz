
"""Owner: Ahmad

Owns: landslide_category, landslide_trigger,
      landslide_size, landslide_setting.

Derived columns:
    trigger_group, human_caused (nullable Boolean).

Proposed decisions pending team approval:
    #2, #3, #4 in docs/decisions.md.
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
    "rain": "rainfall",
    "downpour": "rainfall",
    "continuous_rain": "rainfall",
    "monsoon": "rainfall",
    "tropical_cyclone": "tropical_cyclone",
    "snowfall_snowmelt": "snow_ice",
    "freeze_thaw": "snow_ice",
    "mining": "human_activity",
    "construction": "human_activity",
    "dam_embankment_collapse": "human_activity",
    "leaking_pipe": "human_activity",
    "vibration": "human_activity",
    "earthquake": "geological_activity",
    "volcano": "geological_activity",
    "flooding": "flooding",
    "no_apparent_trigger": "no_apparent_trigger",
    "unknown": "unknown",
    "other": "other",
}


def clean_categories(df: pd.DataFrame) -> pd.DataFrame:

    missing_columns = [
        column for column in SOURCE_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"C4 missing required columns: {missing_columns}"
        )

    cleaned = df.copy()

    initial_rows, initial_cols = cleaned.shape

    print(
        f"[c4] input: rows {initial_rows:,} | "
        f"cols {initial_cols}"
    )

    # C4.1 — Missing value standardization

    print("\n[c4] standardize missing categorical values")

    total_missing = 0

    for column in SOURCE_COLUMNS:

        values = cleaned[column]

        missing = (
            values.isna()
            | values.astype("string")
                    .str.fullmatch(r"\s*", na=False)
        )

        missing_before = int(missing.sum())
        unknown_before = int(values.eq("unknown").sum())
        other_before = int(values.eq("other").sum())

        total_missing += missing_before

        if missing.any():

            if (
                isinstance(values.dtype, pd.CategoricalDtype)
                and "unknown" not in values.cat.categories
            ):
                values = values.cat.add_categories(["unknown"])

            cleaned[column] = values.mask(missing, "unknown")

        missing_after = int(cleaned[column].isna().sum())
        unknown_after = int(cleaned[column].eq("unknown").sum())
        other_after = int(cleaned[column].eq("other").sum())

        print(f"  - {column}:")
        print(
            f"    missing: {missing_before:,} -> "
            f"{missing_after:,}"
        )
        print(
            f"    unknown: {unknown_before:,} -> "
            f"{unknown_after:,}"
        )
        print(
            f"    other: {other_before:,} -> "
            f"{other_after:,} (preserved)"
        )

    print(f"  - total missing values standardized: {total_missing:,}")

    # C4.2 — Trigger grouping

    triggers = cleaned["landslide_trigger"]

    unsupported_triggers = triggers[
        ~triggers.isin(TRIGGER_GROUP_MAP)
    ].unique()

    if len(unsupported_triggers):
        raise ValueError(
            "Unsupported landslide triggers: "
            f"{unsupported_triggers.tolist()}"
        )

    cols_before = cleaned.shape[1]

    cleaned["trigger_group"] = (
        triggers.map(TRIGGER_GROUP_MAP).astype("string")
    )

    original_categories = triggers.nunique()
    grouped_categories = cleaned["trigger_group"].nunique()

    reduction = (
        (1 - grouped_categories / original_categories) * 100
        if original_categories else 0
    )

    print(
        f"\n[c4] add trigger_group: "
        f"rows {len(cleaned):,} -> {len(cleaned):,} | "
        f"cols {cols_before} -> {cleaned.shape[1]}"
    )

    print(
        f"  - unique triggers: {original_categories} -> "
        f"{grouped_categories}"
    )

    print(f"  - category reduction: {reduction:.2f}%")

    print("  - original trigger distribution:")

    for label, count in triggers.value_counts().items():
        print(f"    {label}: {count:,}")

    print("  - grouped trigger distribution:")

    for label, count in cleaned["trigger_group"].value_counts().items():
        print(f"    {label}: {count:,}")

    # C4.3 — Preserve mudslide classification

    mudslide_before = int(
        df["landslide_category"].eq("mudslide").sum()
    )

    mudslide_after = int(
        cleaned["landslide_category"].eq("mudslide").sum()
    )

    print("\n[c4] preserve landslide categories")

    print(
        f"  - mudslide: {mudslide_before:,} -> "
        f"{mudslide_after:,} (preserved)"
    )

    print("  - no valid categories removed or merged")

    # C4.4 — Ordinal landslide size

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

    print("\n[c4] landslide_size -> ordered categorical")

    print(
        "  - order: small < medium < large < "
        "very_large < catastrophic"
    )

    print("  - unknown: unranked, displayed last")

    for label, count in cleaned["landslide_size"].value_counts(
        sort=False
    ).items():
        print(f"    {label}: {count:,}")

    # C4.5 — Human-caused feature

    cols_before = cleaned.shape[1]

    cleaned["human_caused"] = (
        triggers.isin(HUMAN_TRIGGERS).astype("boolean")
    )

    cleaned.loc[
        triggers.isin(UNDETERMINED_TRIGGERS),
        "human_caused"
    ] = pd.NA

    true_count = int(cleaned["human_caused"].eq(True).sum())
    false_count = int(cleaned["human_caused"].eq(False).sum())
    na_count = int(cleaned["human_caused"].isna().sum())

    print(
        f"\n[c4] add human_caused: "
        f"rows {len(cleaned):,} -> {len(cleaned):,} | "
        f"cols {cols_before} -> {cleaned.shape[1]}"
    )

    print(f"  - True: {true_count:,}")
    print(f"  - False: {false_count:,}")
    print(f"  - N/A (undetermined): {na_count:,}")

    print(
        "  - N/A triggers: unknown, other, "
        "no_apparent_trigger"
    )

    # Final summary

    print("\n[c4] cleaning complete")

    print(
        f"  - rows: {initial_rows:,} -> "
        f"{len(cleaned):,}"
    )

    print(
        f"  - columns: {initial_cols} -> "
        f"{cleaned.shape[1]}"
    )

    print("  - no records removed")

    return cleaned
