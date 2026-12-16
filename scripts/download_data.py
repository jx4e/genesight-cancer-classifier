"""Download TCGA Pan-Cancer data from the UCSC Xena PanCanAtlas hub into data/raw/.

Files:
  tcga_expression.tsv.gz   RNA-seq gene expression, batch-corrected, log2(x+1)
                           (genes as rows, ~11k samples as columns)
  tcga_sample_type.tsv.gz  sample type (primary tumour, normal, metastatic) per sample
  tcga_clinical.tsv        clinical data incl. cancer type, stage, survival (TCGA-CDR)

Usage: python scripts/download_data.py
"""

import urllib.request
from pathlib import Path

BASE = "https://pancanatlas.xenahubs.net/download"
FILES = {
    "tcga_expression.tsv.gz": "EB%2B%2BAdjustPANCAN_IlluminaHiSeq_RNASeqV2.geneExp.xena.gz",
    "tcga_sample_type.tsv.gz": "TCGA_phenotype_denseDataOnlyDownload.tsv.gz",
    "tcga_clinical.tsv": "Survival_SupplementalTable_S1_20171025_xena_sp",
}
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for local_name, remote_name in FILES.items():
        dest = RAW_DIR / local_name
        if dest.exists():
            print(f"{local_name}: already downloaded")
            continue
        url = f"{BASE}/{remote_name}"
        print(f"{local_name}: downloading ...")
        tmp = dest.with_suffix(dest.suffix + ".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
        print(f"{local_name}: {dest.stat().st_size / 1e6:.0f} MB")
    print("Done. Next: python scripts/build_dataset.py")


if __name__ == "__main__":
    main()
