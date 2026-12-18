# GeneSight 🧬

*Identifying where a cancer started from its gene activity, across 33 cancer types.*

## The question

Every cell in your body has the same DNA, but different cells switch different genes **on** and **off**. Cancer disrupts this pattern in characteristic ways. **Can we tell which cancer a patient has from gene activity alone, and which genes give it away?**

This relates to a real clinical problem: *cancer of unknown primary*, where a metastatic tumour is found but its origin can't be determined.

## The data

TCGA Pan-Cancer Atlas RNA-seq (batch-corrected, log₂(x+1)), from the [UCSC Xena PanCanAtlas hub](https://xenabrowser.net/datapages/?hub=https://pancanatlas.xenahubs.net:443).

| | |
|---|---|
| Samples | 11,023 (primary tumours, normal tissue, metastases) |
| Genes | 16,335 (named, e.g. `ESR1`) |
| Cancer types | 33 |

### Data decisions (`scripts/build_dataset.py`)
- 46 samples had no cancer-type label → dropped.
- ~16% of samples (mostly STAD, UCEC, OV, ESCA, LAML, COAD) are missing the same block of 4,196 genes. Those **genes** were dropped rather than the samples: dropping the samples would remove whole cancer types, and keeping the genes would let a model learn "missing ⇒ stomach cancer". Cost: some well-known markers (e.g. *KLK3*, *NKX2-1*) are gone.
- `SLC35E2` appears twice (copies only 0.73 correlated) → kept as `SLC35E2` and `SLC35E2_2`.

## Roadmap

| # | Step | ML concepts |
|---|---|---|
| 1 | Explore the data | class balance, distributions |
| 2 | Normalize | log-transform, standardization |
| 3 | Visualize | PCA, t-SNE |
| 4 | Unsupervised | k-means — do cancers cluster without labels? |
| 5 | Baselines | decision tree, naive Bayes, KNN |
| 6 | Linear models | logistic regression (from scratch, gradient descent), softmax, SVM |
| 7 | High dimensions | L1/L2 regularization, feature selection, cross-validation |
| 7b | (Optional) Knowledge-driven features | pathway scores (MSigDB Hallmark) and chromosome-arm averages vs. PCA and L1: interpretability vs. accuracy |
| 8 | Ensembles | random forests, feature importance |
| 9 | Biology | look up the top genes — are they known cancer genes? |
| 10 | (Optional) Demo | Streamlit app |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python scripts/download_data.py   # ~320 MB
python scripts/build_dataset.py   # → data/processed/*.parquet
jupyter lab notebooks/
```

## Project structure

```
data/raw/          downloaded dataset (not committed)
data/processed/    cleaned data (not committed)
notebooks/         exploration and experiments, numbered in order
src/genesight/     reusable code: data loading, from-scratch models
scripts/           data download and build
figures/           plots for this README
tests/             tests for from-scratch models
```

## Results

*Coming soon.*
