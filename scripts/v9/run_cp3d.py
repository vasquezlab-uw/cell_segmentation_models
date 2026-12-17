#!/usr/bin/env python
"""Run a Cellpose model on a 3D (Z,Y,X) stack; save labelled masks and the cell-probability map.

    python scripts/run_cp3d.py --image stack.tif --model models/tubule_combined_v9_e100 \
        --out out/ --anisotropy 2.03 --cellprob_threshold 0 --flow3D_smooth 1 --min_size 1000
"""
import argparse
from pathlib import Path

import numpy as np
import tifffile
from cellpose import models


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True, help="3D TIFF, axes Z,Y,X")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--anisotropy", type=float, required=True, help="z-step / xy pixel size")
    ap.add_argument("--cellprob_threshold", type=float, default=0.0)
    ap.add_argument("--flow3D_smooth", type=float, default=0)
    ap.add_argument("--min_size", type=int, default=15, help="smallest cell kept, in voxels")
    ap.add_argument("--niter", type=int, default=None, help="dynamics iterations (default: Cellpose's)")
    ap.add_argument("--augment", action="store_true", help="test-time flips over overlapping tiles")
    ap.add_argument("--tile_overlap", type=float, default=0.1)
    ap.add_argument("--tile_norm_blocksize", type=int, default=0, help="local normalization block, px (0 = off)")
    ap.add_argument("--percentile", type=float, nargs=2, default=None, metavar=("LOW", "HIGH"),
                    help="normalization percentiles (Cellpose default 1 99)")
    ap.add_argument("--diameter", type=float, default=None)
    ap.add_argument("--batch_size", type=int, default=8)
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()

    img = tifffile.imread(a.image)
    if img.ndim != 3:
        raise SystemExit(f"Expected a 3D (Z,Y,X) image, got shape {img.shape}")
    normalize = {"tile_norm_blocksize": a.tile_norm_blocksize}
    if a.percentile:
        normalize["percentile"] = list(a.percentile)
    print(f"image {img.shape} {img.dtype} | {vars(a)}", flush=True)

    model = models.CellposeModel(gpu=not a.cpu, pretrained_model=a.model)
    masks, flows, _ = model.eval(
        img, do_3D=True, z_axis=0, anisotropy=a.anisotropy,
        cellprob_threshold=a.cellprob_threshold, flow3D_smooth=a.flow3D_smooth,
        min_size=a.min_size, niter=a.niter, augment=a.augment, tile_overlap=a.tile_overlap,
        normalize=normalize, diameter=a.diameter, batch_size=a.batch_size)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = Path(a.image).name.split(".")[0]
    masks = np.asarray(masks)
    tifffile.imwrite(out / f"{name}_cp_masks.tif",
                     masks.astype(np.uint16 if masks.max() < 65535 else np.uint32), compression="zlib")
    tifffile.imwrite(out / f"{name}_cellprob.tif", np.asarray(flows[2], np.float32), compression="zlib")
    print(f"masks {masks.shape}, {int(masks.max())} cells | saved to {out.resolve()}", flush=True)


if __name__ == "__main__":
    main()
