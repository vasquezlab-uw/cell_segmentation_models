#!/usr/bin/env python
"""Assemble the v9 training set: every v6 crop + the v7c full-tube slices with >= 70% coverage.

    python scripts/build_v9_dataset.py --crops tubule_crops_v6 --fulltube fulltube_v7c --out combined_v9

Inputs
  <crops>/{train,test}/NAME.tif + NAME_masks.tif      hand-annotated crops (kept as split)
  <fulltube>/{train,test}/...                         full-tube slices
  <fulltube>/split_v7c.csv  columns: file, masks, split, coverage
                            coverage = fraction of the tubule in that slice that is annotated
Output
  <out>/{train,test}/  image + _masks pairs, keeping each source's existing 80/20 split.

For the published v9 run this gives train 430 (160 crops + 270 full) and test 102 (40 + 62),
with 145 full-tube slices dropped for low coverage.
"""
import argparse
import csv
import shutil
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--crops", required=True, type=Path)
    ap.add_argument("--fulltube", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--min_coverage", type=float, default=0.70)
    a = ap.parse_args()

    for s in ("train", "test"):
        (a.out / s).mkdir(parents=True, exist_ok=True)

    # 1) crops: copy all, skipping Cellpose's cached _flows files
    n_crops = {"train": 0, "test": 0}
    for s in ("train", "test"):
        for f in sorted((a.crops / s).glob("*.tif")):
            if f.name.endswith("_flows.tif"):
                continue
            shutil.copy2(f, a.out / s / f.name)
            n_crops[s] += f.name.endswith("_masks.tif")

    # 2) full-tube slices: keep well-annotated ones only
    n_full = {"train": 0, "test": 0, "dropped": 0}
    with open(a.fulltube / "split_v7c.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            if float(r["coverage"]) < a.min_coverage:
                n_full["dropped"] += 1
                continue
            for f in (r["file"], r["masks"]):
                shutil.copy2(a.fulltube / r["split"] / f, a.out / r["split"] / f)
            n_full[r["split"]] += 1

    for s in ("train", "test"):
        imgs = [p for p in (a.out / s).glob("*.tif") if not p.name.endswith("_masks.tif")]
        missing = [p.name for p in imgs if not (p.with_name(p.stem + "_masks.tif")).exists()]
        print(f"{s:5s}: {n_crops[s] + n_full[s]} pairs (crops {n_crops[s]}, full-tube {n_full[s]})"
              + (f" | {len(missing)} images WITHOUT masks: {missing[:5]}" if missing else ""))
    print(f"full-tube slices dropped (coverage < {a.min_coverage:.2f}): {n_full['dropped']}")


if __name__ == "__main__":
    main()
