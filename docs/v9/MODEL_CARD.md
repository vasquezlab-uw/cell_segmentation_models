# Model card: tubule_combined_v9_e100

## Summary
| | |
|---|---|
| Architecture | Cellpose-SAM (Cellpose 4.x), full fine-tune |
| Starting weights | stock `cpsam` |
| Task | instance segmentation of cells, 2D slices and 3D stacks (`do_3D`) |
| Input | single-channel fluorescence, membrane / lamin-type labels |
| Output | labelled masks (one integer per cell), flows, cell probability |
| File | `tubule_combined_v9_e100`, ~1.2 GB, PyTorch state dict loadable by `cellpose.models.CellposeModel` |

## Training data
430 hand-annotated 2D images, from two sources with their own 80/20 train/test splits kept intact:

| Source | Train | Test |
|---|---|---|
| v6 crops: small regions cut from XY, XZ and YZ views of the tubule | 160 | 40 |
| v7c full-tube slices with ≥ 70 % of the tubule annotated | 270 | 62 |
| **Total** | **430** | **102** |

What changed from v8: 145 full-tube slices with less than 70 % of their tubule annotated were removed
from both train and test. Unannotated cells in those slices taught the model that dim tissue is
background. Every image also needs at least 5 annotated cells (`--min_train_masks 5`).

## Training procedure
`slurm/train_v9.sbatch`: AdamW, learning rate 1e-5, weight decay 0.1, batch size 1, 100 epochs,
checkpoint every 10 epochs. One GPU, 1 h 06 min. The published weights are the final (epoch 100) model.

## Evaluation
On the 102 held-out test images, AP@0.5 rises from 0.329 (stock `cpsam`) to 0.562, and AP@0.75 from
0.211 to 0.312. The gain is largest in the axial (XZ, YZ) views, where the stock model does worst.
See `docs/v9/results/`.

## Limitations
- **Train/test leakage.** Full-tube training slices pass through some cells that are also in the v6
  test crops, and neighbouring slices of one stack fall on both sides of the split. Test scores are
  therefore optimistic.
- **Incomplete labels.** Some annotated images still miss real cells, so some counted false
  positives are correct detections.
- **Deep, dim tissue.** Segmentation is weakest in the deepest slices of thick samples (e.g. z 72–76 of
  the lamin stack). Check those regions by eye.
- **Domain.** Trained on denoised images from one imaging setup. Raw or deconvolved data look
  different and may need re-validation or extra training slices.
- **3D settings matter.** `anisotropy` must match the acquisition; `cellprob_threshold` and
  `flow3D_smooth` change cell counts and boundaries noticeably.

## Intended use
Research segmentation of cells in similar tubule imaging data, as a starting point that a person
checks and corrects. Not validated for quantitative claims without manual review.
