# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/).

## [1.2.1] - 2026-12-18

Packaging, documentation and continuous-integration changes only. Code paths, result files and
figures are identical to 1.2.0; this is the version archived on Zenodo for the published article.

### Fixed
- The `verify` workflow runs on `ubuntu-24.04` instead of `ubuntu-latest`, with `fail-fast: false`.
  `ubuntu-latest` moved to Ubuntu 26.04 in late 2026 and `actions/setup-python` provides no
  Python 3.9 build for that image, so the 3.9 job failed at its setup step and fail-fast cancelled
  the 3.11 and 3.12 jobs before they ran. Python 3.9 remains supported and tested.
- The GitHub Actions workflows use `actions/checkout@v6`, `actions/setup-python@v6` and
  `actions/upload-artifact@v6`, which run on Node 24. The previous majors run on Node 20, which
  GitHub removed from its runners on 2026-09-23, so the `verify` workflow failed at its first step
  on every push after that date; the failure was in the runner, not in the code (the same steps
  pass locally on Python 3.9, 3.11 and 3.12). The `verify` workflow installs only the `dev` extra,
  which now carries everything its steps need.
- The `dev` extra now includes pandas, matplotlib and pyflakes, so that `pip install -e ".[dev]"` is
  enough for the three reproduction commands of the README (`scripts/verify_results.py` and
  `figures/build_figures.py` import pandas; the figure script imports matplotlib) and for `make lint`.
  Previously those two scripts failed with `ModuleNotFoundError: No module named 'pandas'` unless the
  `analysis` extra was installed as well.
- `data/README.md` described `data/frontier/` as holding all ten frontier prediction files; it holds
  three (the ones retrievable from the Matbench Discovery repository history), as `data/frontier/README.md`
  and `experiments/README.md` already said.

## [1.2.0] - 2026-11-23
### Fixed
- `certdisc.core._z`: the upper-tail branch of the normal-quantile approximation, used for confidence
  levels above about 95.2 percent that are not in the lookup table (90, 95 and 99 percent), returned the
  quantile with the wrong sign, so an interval requested at, for example, 98 percent or 99.9 percent came
  out reversed (reported in peer review); levels at or below 95 percent were unaffected. The
  quantile is now computed with the correct branch signs and refined by one Halley step on `erfc`
  (accurate to about 1e-14 at ordinary levels and to about 1e-9 in the far tail), and `tests/test_quantile.py` checks every level against the
  normal CDF. No reported result is affected: every analysis in the paper uses the 95 percent level,
  which is read from the table.
- `certdisc.__version__` reported 1.0.0; it now matches the package version.
### Added
- `experiments/exp6_error_filter_audit.py`: per-model audit of the 5 eV/atom prediction-error filter
  (structures without a prediction, structures removed, their identifiers and errors, the largest
  retained errors, and the effect the removed structures would have had on the flagged pools), with
  result files under `experiments/results/`.
- `experiments/fetch_frontier_from_git.sh`: retrieves the MACE-MPA-0, DPA3-v1-OpenLAM and MatterSim v1 5M
  prediction files from the Matbench Discovery repository history (same predictions as the figshare files;
  census columns of Table 1 reproduce exactly) for environments where figshare is not reachable;
  `MODELS=available` runs `exp6` on the five earlier models plus every frontier file present. The
  committed `exp6_*_8models.csv` files are that run; `exp6_named_structures*.csv` reports every model's
  prediction for the two structures named in review.
- `data/frontier/`: the three git-history prediction files (MACE-MPA-0, DPA3-v1-OpenLAM, MatterSim v1 5M)
  are tracked, as the repository's data policy intends for frontier files, so that `MODELS=available`
  runs from a clone; the seven figshare-only files are fetched by `experiments/fetch_frontier.sh`.
- `scripts/verify_results.py`: nine checks for the audit (59 in total).
### Changed
- Documentation now uses the manuscript's second-revision figure numbering: `fig3_budget_real` is
  main-text Fig. 2 and `fig2_synthetic_validation` is Supplementary Fig. 1 (file names unchanged).

## [1.1.1] - 2026-10-14
### Added (results)
- `experiments/results/*_15models.csv`: the fifteen-model re-execution (90/90 and 28/28 identical to the
  run of record) and the shared-sample comparison on the fifteen-model union, with five checks in
  `verify_results.py` (50 in total).
### Fixed
- `scripts/compare_results.py` (and `make compare`): numerical comparison of re-executed outputs
  with the committed files, replacing a byte-identity check that fails across CPU architectures.
- `experiments/fetch_frontier.sh` and the streamed loader used figshare's landing URLs
  (`figshare.com/files/<id>`), and the `ndownloader` form answers a plain HTTP client with
  status 202 and an empty body; both now use the figshare API endpoint
  (`api.figshare.com/v2/file/download/<id>`, recorded as `download_url` in
  `frontier_pred_files.json`), which redirects to the file, and send a User-Agent header. A failed download is deleted
  rather than left as an empty file.
### Changed
- Documentation rewritten (README, methods note, contributing guide, data dictionary); new
  `docs/VERIFICATION.md` and `Makefile`; figure-reproduction claim qualified by matplotlib
  version, with the rendering environment recorded in `figures/output/ENVIRONMENT.txt`;
  `LICENSE-DATA` names the directories it covers; project URLs added to `pyproject.toml`.
### Added
- `.github/workflows/reproduce.yml`: re-runs the experiments from the public inputs on a hosted
  runner, requires byte-identical outputs, and re-executes the run of record for all fifteen
  models from the figshare-hosted files.
- `notebooks/experiments.ipynb`: the re-execution and revision experiments as a notebook, with every
  input streamed from its public URL (no data download).
- `notebooks/analysis.ipynb`: drafting-workflow remarks removed from its markdown and messages.
- `requirements-lock.txt`: exact versions of the environment that rendered the figures; the
  notebook now writes to `results_rerun/` instead of overwriting `results/`; `make notebook`
  and `make experiments-all` targets.
- `WBM_DATA_SOURCE=url`: every experiment input can be streamed from its public URL into
  memory with checksum or size verification and no file written to disk.

## [1.1.0] - 2026-10-14
### Changed
- `scripts/verify_results.py`: removed a check that could never fail; the script now exits
  nonzero on any failure; 15 checks added for the numbers introduced or corrected in the
  revised manuscript (45 checks in total, run as `python scripts/verify_results.py results experiments/results`).
- `figures/build_figures.py`: now reproduces the manuscript's Figure 3 (log width axis,
  per-threshold mean coverage in panel c, no overlapping labels); descriptive panel titles;
  generated outputs tracked under `figures/output/` with the rendering environment recorded in `figures/output/ENVIRONMENT.txt`.
- `notebooks/analysis.ipynb`: removed a hard-coded working directory and a stale embedded
  copy of the toolkit; imports `certdisc`; starts from the repository root or `notebooks/`;
  stale "/9 pairs" and "ten models" strings fixed; outputs cleared.
- `src/certdisc/core.py`: header documents the cross-check against `ppi_py` and the relation
  of the tuned coefficient to PPI++.
- Repository URL corrected to KurbanIntelligenceLab/certified-discovery.
### Added
- `experiments/`: independent re-implementation of the data pipeline (`wbm_data.py`) and
  the revision experiments: census and run-of-record reproduction (EXP-0, EXP-5), oracle
  budgets (EXP-1), benchmark-precision transfer (EXP-2), cost proxy (EXP-3), shared-sample
  model comparison (EXP-4), with their result files; `fetch_data.sh` (pinned, checksummed
  inputs) and `fetch_frontier.sh` with `frontier_pred_files.json` for the ten frontier
  models; a `MODELS=all` fifteen-model mode.
- `experiments/verification/`: exact-enumeration checks of Theorem 1, Lemma 1, Corollary 1
  and Propositions 2-3, and the `ppi_py` cross-check.
- `tests/test_theory.py`: the exact-enumeration checks as unit tests.

## [1.0.0] - 2026-07-04
### Added
- Initial public release accompanying the manuscript "Certified discovery:
  statistically valid materials screening claims from a small DFT verification
  budget."
- `certdisc` estimator library (numpy-only): classical and prediction-powered
  intervals for discovery precision, stable-material counts, and paired model
  comparisons; closed-form budget rule; stratified PPI with Neyman allocation;
  coverage and budget-curve harnesses.
- `scripts/verify_results.py` - independent re-derivation of every headline
  number in the paper (28 checks).
- `figures/build_figures.py` - regenerates Figures 2 and 3 (vector PDF + 600 dpi PNG).
- `figures/make_assets.py` - regenerates the README visuals (hero, method diagram, headline figure).
- `results/` - per-figure and per-table source data with an SHA-256 manifest.
- Full test suite, CI, and API/methods documentation.
