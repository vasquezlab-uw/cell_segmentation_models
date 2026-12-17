# Results from the v9 run

| File | Contents |
|---|---|
| `v9_test_summary.csv` | mean AP on v9's 102-image held-out test set, stock `cpsam` vs v9 |
| `inference_counts.csv` | cells found by 3D inference on two whole stacks never used for training, v8 vs v9 |
| `training_split.csv` | how many images went into train and test |

Per-image scores and predicted masks were written by `scripts/eval_cellpose.py` to
`results/tubule_combined_v9_e100_all/` on the cluster. <!-- TODO: copy per_image.csv and summary.csv
from the cluster into this folder before publishing (docs/RELEASE_CHECKLIST.md). -->

Blank cells in `inference_counts.csv` were not recorded in the run log.
