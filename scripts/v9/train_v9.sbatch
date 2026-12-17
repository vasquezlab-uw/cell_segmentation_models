#!/bin/bash
#SBATCH --job-name=cp_combined_v9
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#
# Fine-tune Cellpose-SAM on the v9 training set, then score it against the stock model.
# Submit from the dataset folder built by scripts/v9/build_v9_dataset.py (it holds train/ and test/):
#     mkdir -p logs && sbatch ../scripts/v9/train_v9.sbatch
# Override without editing:  sbatch --export=ALL,EPOCHS=50,PY=/path/to/python ../scripts/v9/train_v9.sbatch
#
# The published model ran with exactly these defaults (1 h 06 min on one GPU).
set -euo pipefail

PY=${PY:-python}                         # python of an env with cellpose installed
REPO=${REPO:-..}                         # repo root (default assumes you submit from <repo>/combined_v9)
BASE=${BASE:-cpsam}                      # stock Cellpose-SAM weights to start from
EPOCHS=${EPOCHS:-100}
SAVE_EVERY=${SAVE_EVERY:-10}             # extra checkpoint every N epochs (~1.2 GB each)
LR=${LR:-1e-5}
NAME=${NAME:-tubule_combined_v9_e${EPOCHS}}
MODEL=train/models/$NAME

nvidia-smi || true
echo "train: $(ls train/*_masks.tif | wc -l) pairs | test: $(ls test/*_masks.tif | wc -l) pairs"

# 1) fine-tune. Cellpose-SAM defaults: AdamW, weight decay 0.1, batch 1.
#    test/ is only used for the per-epoch test loss in the log.
$PY -m cellpose --train --use_gpu --verbose \
    --dir train --test_dir test --mask_filter _masks --pretrained_model "$BASE" \
    --learning_rate "$LR" --weight_decay 0.1 --n_epochs "$EPOCHS" --train_batch_size 1 \
    --min_train_masks 5 --save_every "$SAVE_EVERY" --save_each --model_name_out "$NAME"

# 2) score fine-tuned vs stock on the held-out test images
$PY "$REPO/scripts/v9/eval_cellpose.py" --test_dir test --model "$MODEL" --baseline "$BASE" \
    --out "results/${NAME}_all"

echo "Done: $(date)"
