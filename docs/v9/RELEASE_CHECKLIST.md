# Before making this repository public

These are the things only you can do, because the files live on Tillicum / your Mac.

- [ ] **Diff the scripts against the cluster copies.** `scripts/` and `slurm/` were rebuilt from the
      commands used for v9, with cluster paths made configurable. Compare with
      `/gpfs/scrubbed/inativid/cell_seg_v4_training/combined_v9/{train_combined.sbatch,eval_cellpose.py}`
      and `run_cp3d_v2.py`, and bring over anything that differs.
- [ ] **Confirm the starting weights.** `slurm/train_v9.sbatch` uses `BASE=cpsam`; check it matches the `BASE=` line in the cluster script (an earlier round used `cpsam_v2`).
- [ ] **Copy the score tables.** From `combined_v9/results/tubule_combined_v9_e100_all/`, copy
      `summary.csv` and `per_crop.csv` into `docs/v9/results/` (drop the `pred_*` mask folders).
- [ ] **Add the training log** if you want the loss curve public: `combined_v9/logs/cp_combined_v9_*.out`.
- [ ] **Upload the weights.** Create a GitHub release `v9.0.0` and attach
      `combined_v9/train/models/tubule_combined_v9_e100` (release assets can be up to 2 GB).
      For a DOI, also deposit it on Zenodo (or Hugging Face / BioImage Model Zoo).
      Then set `REPO` and `SHA256` in `scripts/download_weights.sh`:
      `sha256sum tubule_combined_v9_e100`.
- [ ] **Fill in the TODOs:** author names and ORCID in `CITATION.cff`, copyright holder in `LICENSE`,
      dataset link in `README.md`.
- [ ] **Decide on the data.** Unpublished images and annotations should stay out of the repo unless
      your PI agrees; a deposit (BioImage Archive, Zenodo) can be linked later.
- [ ] Push:
      ```bash
      gh repo create tubule-cellpose-v9 --private --source . --push   # switch to --public when ready
      ```
