#!/bin/bash
#SBATCH --job-name=cp_v9_infer3d
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:30:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#
# 3D inference on one stack over a small grid of cellprob thresholds.
#     sbatch --export=ALL,IMAGE=stack.tif,ANISO=2.03 scripts/v9/infer_3d_v9.sbatch
# ANISO = z-step / xy pixel size of your acquisition.
set -euo pipefail

PY=${PY:-python}
REPO=${REPO:-.}                          # repo root (default assumes you submit from it)
MODEL=${MODEL:-$REPO/models/tubule_combined_v9_e100}
IMAGE=${IMAGE:?set IMAGE=/path/to/stack.tif}
ANISO=${ANISO:?set ANISO=<z-step / xy pixel size>}
SMOOTH=${SMOOTH:-1}
MIN_SIZE=${MIN_SIZE:-1000}
CELLPROBS=${CELLPROBS:-"0 -2"}
OUT=${OUT:-inference/$(basename "${IMAGE%%.*}")_v9}

for cp in $CELLPROBS; do
    echo "=== smooth $SMOOTH cellprob $cp  $(date)"
    $PY "$REPO/scripts/v9/run_cp3d.py" --image "$IMAGE" --model "$MODEL" --anisotropy "$ANISO" \
        --flow3D_smooth "$SMOOTH" --cellprob_threshold "$cp" --min_size "$MIN_SIZE" \
        --out "$OUT/sm${SMOOTH}_cp${cp}"
done
echo "Done: $(date)"
