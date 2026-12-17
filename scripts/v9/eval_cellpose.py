#!/usr/bin/env python
"""Score a Cellpose model (and optionally a baseline) on annotated 2D test images.

    python scripts/eval_cellpose.py --test_dir combined_v9/test \
        --model models/tubule_combined_v9_e100 --baseline cpsam --out results/v9_all

test_dir holds NAME.tif + NAME_masks.tif pairs. Writes
  <out>/per_image.csv  AP@0.5/0.75/0.9 and TP/FP/FN for every image and model
  <out>/summary.csv    mean AP per model: overall, per dataset and per plane (XY/XZ/YZ)
  <out>/pred_<model>/  predicted masks, NAME_pred.tif

AP = TP / (TP + FP + FN) at each IoU threshold (Cellpose / StarDist definition).
Dataset = the part of the file name before the first underscore; plane = an _XY_/_XZ_/_YZ_ token.
"""
import argparse
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from cellpose import metrics, models

THR = [0.5, 0.75, 0.9]


def load_pairs(test_dir):
    imgs = sorted(p for p in Path(test_dir).glob("*.tif")
                  if not p.name.endswith(("_masks.tif", "_flows.tif", "_pred.tif")))
    pairs = [(p, p.with_name(p.stem + "_masks.tif")) for p in imgs]
    pairs = [(i, m) for i, m in pairs if m.exists()]
    if not pairs:
        raise SystemExit(f"No NAME.tif + NAME_masks.tif pairs in {test_dir}")
    return pairs


def describe(name):
    plane = re.search(r"_(XY|XZ|YZ)(_|$)", name)
    return name.split("_")[0], plane.group(1) if plane else "NA"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test_dir", required=True)
    ap.add_argument("--model", required=True, help="path to the fine-tuned model")
    ap.add_argument("--baseline", default=None, help="stock model to compare against, e.g. cpsam")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()

    pairs = load_pairs(a.test_dir)
    imgs = [tifffile.imread(i) for i, _ in pairs]
    gts = [tifffile.imread(m).astype(np.int32) for _, m in pairs]
    print(f"{len(pairs)} test images from {a.test_dir}", flush=True)

    runs = [("finetuned", a.model)] + ([("baseline", a.baseline)] if a.baseline else [])
    rows = []
    for tag, path in runs:
        model = models.CellposeModel(gpu=not a.cpu, pretrained_model=path)
        preds = model.eval(imgs)[0]
        pred_dir = Path(a.out) / f"pred_{tag}"
        pred_dir.mkdir(parents=True, exist_ok=True)
        for (img_path, _), p in zip(pairs, preds):
            tifffile.imwrite(pred_dir / f"{img_path.stem}_pred.tif", np.asarray(p).astype(np.uint16),
                             compression="zlib")
        ap_, tp, fp, fn = metrics.average_precision(gts, [np.asarray(p) for p in preds], threshold=THR)
        for k, (img_path, _) in enumerate(pairs):
            dataset, plane = describe(img_path.stem)
            row = {"model": tag, "image": img_path.stem, "dataset": dataset, "plane": plane,
                   "n_true": int(len(np.unique(gts[k])) - 1),
                   "n_pred": int(len(np.unique(preds[k])) - 1)}
            for j, t in enumerate(THR):
                row.update({f"AP{t}": ap_[k, j], f"TP{t}": int(tp[k, j]),
                            f"FP{t}": int(fp[k, j]), f"FN{t}": int(fn[k, j])})
            rows.append(row)

    df = pd.DataFrame(rows)
    os.makedirs(a.out, exist_ok=True)
    df.to_csv(Path(a.out) / "per_image.csv", index=False)
    cols = [f"AP{t}" for t in THR]
    summ = pd.concat([
        df.groupby("model")[cols].mean().assign(group="all"),
        df.groupby(["model", "dataset"])[cols].mean().reset_index(level=1).rename(columns={"dataset": "group"}),
        df.groupby(["model", "plane"])[cols].mean().reset_index(level=1).rename(columns={"plane": "group"}),
    ]).reset_index()[["model", "group"] + cols].round(3)
    summ.to_csv(Path(a.out) / "summary.csv", index=False)
    print(summ.to_string(index=False))


if __name__ == "__main__":
    main()
