# Data format

## 2D training / test images
Each annotated image is a pair in the same folder:

```
NAME.tif          2D image (Y, X), any integer or float dtype
NAME_masks.tif    2D label image, same shape: 0 = background, 1..N = cells
```
Cellpose may also write `NAME_flows.tif` caches next to them; the scripts ignore these.

File names carry metadata that `eval_cellpose.py` reads when grouping scores:
- **dataset** is the text before the first underscore (e.g. `recomb40x` in `recomb40x_full_XY_z076`);
- **plane** comes from an `_XY_`, `_XZ_` or `_YZ_` token.

## Full-tube split table
`build_v9_dataset.py` expects `split_v7c.csv` in the full-tube folder:

| column | meaning |
|---|---|
| `file` | image file name |
| `masks` | mask file name |
| `split` | `train` or `test` |
| `coverage` | fraction (0–1) of the tubule in that slice that is annotated |

## 3D stacks
`run_cp3d.py` takes a single-channel TIFF with axes (Z, Y, X). Set `--anisotropy` to the z-step
divided by the xy pixel size (for example 0.5 µm / 0.1199 µm ≈ 4.17).
