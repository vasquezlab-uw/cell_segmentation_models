# Training notes

## How v9 came about
| Model | Training data | What we learned |
|---|---|---|
| v6 crops (e20) | 160 small crops | good boundaries, but over-segments whole stacks (thousands of cells) |
| v7c | full-tube slices | sees whole tubules, but unannotated cells teach "dim = background" |
| v8 | v6 crops + all v7c slices (544 train) | balanced, but still misses dim deep cells |
| **v9** | v6 crops + v7c slices with ≥ 70 % coverage (430 train) | best test AP so far; same cell counts as v8 on whole stacks |

## Steps
1. Build the dataset:
   ```bash
   python scripts/v9/build_v9_dataset.py --crops tubule_crops_v6 --fulltube fulltube_v7c --out combined_v9
   ```
   Expect `train: 430 pairs (crops 160, full-tube 270)`, `test: 102 pairs (crops 40, full-tube 62)`
   and `145` dropped.
2. Train and score:
   ```bash
   cd combined_v9 && mkdir -p logs && sbatch --export=ALL,PY=/path/to/env/bin/python ../scripts/v9/train_v9.sbatch
   ```
3. Watch the loss: `grep -E "train_loss|test_loss" logs/cp_combined_v9_*.out | tail`.
   Checkpoints `tubule_combined_v9_e100_epoch_0010` … `_0090` plus the final model appear in
   `train/models/`. Saving every epoch (`SAVE_EVERY=1`) costs about 120 GB.
4. Run on whole stacks with `scripts/v9/infer_3d_v9.sbatch` and check deep slices in napari.

## Next round
To make v10, run v9 on all train and test images, correct its masks by hand (don't train on
uncorrected predictions: they copy the model's own mistakes), and keep any image you move into
training out of the next test set.
