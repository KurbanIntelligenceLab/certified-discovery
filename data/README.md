# data/

Inputs for `experiments/` (not tracked, except `frontier/`).

- `experiments/fetch_data.sh` downloads the WBM summary and the five earlier models'
  prediction files from the Matbench Discovery repository at tag v1.3.1 into this
  directory and checks them against `SHA256SUMS`.
- `frontier/` is where the ten frontier models' discovery prediction files go (see
  `experiments/frontier_pred_files.json` for names, figshare URLs and sizes;
  `experiments/fetch_frontier.sh` downloads them on a machine with figshare access).
  Three of them are tracked in git: MACE-MPA-0, DPA3-v1-OpenLAM and MatterSim v1 5M, retrieved
  from the Matbench Discovery repository history by `experiments/fetch_frontier_from_git.sh`
  (checksums in that script). With only these three, use `MODELS=available`; `MODELS=all` needs
  the other seven files from figshare.

The `results/` directory of the repository (run of record) does not depend on anything
here; these inputs are only needed to re-execute the experiments.
