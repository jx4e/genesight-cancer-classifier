"""Loading the TCGA Pan-Cancer dataset."""

import json
from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parents[2] / "data" / "processed"

# TCGA study codes -> plain-English names
CANCER_NAMES: dict[str, str] = json.loads(
    (Path(__file__).parent / "cancer_names.json").read_text()
)


# Sample types that show each cancer where it started (see notebooks/01_explore.ipynb)
PRIMARY_SAMPLE_TYPES = [
    "Primary Tumor",
    "Primary Blood Derived Cancer - Peripheral Blood",  # LAML (leukaemia)
]


def load_dataset(
    processed_dir: Path = PROCESSED_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (X, meta).

    X:    one row per sample, one column per gene (named, e.g. ESR1),
          values = log2(normalized expression + 1).
    meta: one row per sample (same order as X) with columns
          patient, cancer_type, sample_type, primary_disease.

    Run scripts/download_data.py then scripts/build_dataset.py first.
    """
    X = pd.read_parquet(processed_dir / "expression.parquet")
    meta = pd.read_parquet(processed_dir / "samples.parquet").loc[X.index]

    return X, meta


def load_primary(
    processed_dir: Path = PROCESSED_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (X, meta) for primary cancers only: 9,848 samples, 33 cancer types.

    Keeps PRIMARY_SAMPLE_TYPES (primary tumours, plus LAML's blood samples,
    since leukaemia's primary cancer is in the blood). Drops normal tissue
    (not cancer), metastases (kept aside to test on later) and recurrences.
    """
    X, meta = load_dataset(processed_dir)
    assert (X.index == meta.index).all()

    mask = meta["sample_type"].isin(PRIMARY_SAMPLE_TYPES)
    return X[mask], meta[mask]
