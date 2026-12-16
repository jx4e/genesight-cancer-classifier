"""Turn the raw TCGA downloads into analysis-ready files in data/processed/.

Outputs:
  expression.parquet  samples × genes, float32, log2(normalized count + 1)
  samples.parquet     one row per sample: patient, cancer_type, sample_type, primary_disease

Usage: python scripts/build_dataset.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    print("Reading expression matrix (takes a minute or two) ...")
    expr = pd.read_csv(RAW / "tcga_expression.tsv.gz", sep="\t", index_col=0, na_values=["NA", ""])
    expr.index = expr.index.astype(str)
    # SLC35E2 appears twice (two different loci sharing an old name: correlation ~0.73).
    # Keep both under distinct names.
    dup_counts = expr.groupby(level=0).cumcount()
    expr.index = [g if n == 0 else f"{g}_{n + 1}" for g, n in zip(expr.index, dup_counts)]
    expr.index.name = "gene"
    X = expr.T.astype(np.float32)  # rows = samples, columns = genes
    X.index.name = "sample"
    del expr
    print(f"  {X.shape[0]} samples × {X.shape[1]} genes")

    # Labels
    stype = pd.read_csv(RAW / "tcga_sample_type.tsv.gz", sep="\t").set_index("sample")
    clin = pd.read_csv(RAW / "tcga_clinical.tsv", sep="\t", low_memory=False)
    # Cancer type is a property of the patient, so map via patient ID
    # (normal and metastatic samples of a patient get that patient's cancer type)
    patient_type = clin.drop_duplicates("_PATIENT").set_index("_PATIENT")["cancer type abbreviation"]

    meta = pd.DataFrame(index=X.index)
    meta["patient"] = meta.index.str[:12]
    meta["cancer_type"] = meta["patient"].map(patient_type)
    meta["sample_type"] = stype["sample_type"].reindex(meta.index)
    meta["primary_disease"] = stype["_primary_disease"].reindex(meta.index)

    missing = meta["cancer_type"].isna().sum()
    print(f"  samples without a cancer type label: {missing} (dropped)")
    keep = meta["cancer_type"].notna()
    X, meta = X[keep], meta[keep]

    # Missing values: ~16% of samples (mostly STAD, UCEC, OV, ESCA, LAML, COAD) lack the
    # same block of ~1.5-3.8k genes, likely from an older sequencing platform.
    # Dropping those samples would remove whole cancer types, and keeping the genes
    # would let a model learn "missing => stomach cancer" (leakage). So drop the genes.
    na_genes = X.columns[X.isna().any()]
    print(f"  genes with any missing values: {len(na_genes)} (dropped)")
    X = X.drop(columns=na_genes)

    X.to_parquet(OUT / "expression.parquet")
    meta.to_parquet(OUT / "samples.parquet")
    print(f"Saved {X.shape[0]} samples × {X.shape[1]} genes to {OUT}")
    print(meta["sample_type"].value_counts().to_string())


if __name__ == "__main__":
    main()
