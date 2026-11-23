"""EXP-6: audit of the prediction-error filter (data cleaning).

For every model: the number of WBM structures with a prediction, the number without one, the number
removed by the Matbench Discovery convention |E_form,pred - E_form,DFT| > 5 eV/atom, the removed
identifiers with their errors, the largest retained errors, and what the removed structures would have
done to the tau = 0 flagged pool had they been kept (how many would have been flagged, and how many of
those are truly stable). Writes results/exp6_error_filter_audit.csv (one row per model) and
results/exp6_error_filter_removed.csv (one row per removed structure).

    python exp6_error_filter_audit.py                   # five earlier models (GitHub-hosted files)
    MODELS=all python exp6_error_filter_audit.py        # all fifteen (frontier files in data/frontier/ or streamed)
    MODELS=available python exp6_error_filter_audit.py  # five earlier models plus every frontier file present in data/frontier/

Output files carry the suffix _<n>models when n differs from five. A third file,
results/exp6_named_structures<suffix>.csv, reports every model's prediction for the two structures named
in peer review, wbm-4-28290 and wbm-5-11353.
"""
import os

import pandas as pd

from wbm_data import DATA, EFORM, FILES, FRONTIER, FRONTIER_SIZES, FRONTIER_URLS, FILE_URLS, TRUTH, WBM_FILE, WBM_URL, _pred_column, _read_csv

MODE = os.environ.get("MODELS", "five")
THRESHOLD = 5.0  # eV/atom, Matbench Discovery convention
NAMED = ("wbm-4-28290", "wbm-5-11353")  # structures named in peer review

wbm = _read_csv(WBM_FILE, WBM_URL, WBM_FILE).set_index("material_id")
files = dict(FILES)
if MODE == "all":
    files.update(FRONTIER)
elif MODE == "available":
    files.update({m: f for m, f in FRONTIER.items() if os.path.isfile(os.path.join(DATA, f))})
elif MODE != "five":
    raise SystemExit("MODELS must be 'five', 'all' or 'available'")
rows, removed_rows, named_rows = [], [], []
for m, f in files.items():
    url = FRONTIER_URLS.get(m) or FILE_URLS.get(m)
    p = _read_csv(f, url, os.path.basename(f), FRONTIER_SIZES.get(m)).set_index("material_id")
    e = p[_pred_column(p, m)].reindex(wbm.index)
    err = e - wbm[EFORM]
    missing = e.isna()
    removed = err.abs() > THRESHOLD
    kept_err = err[~removed & ~missing].abs()
    # effect of keeping the removed structures at tau = 0
    ehull_pred = wbm[TRUTH] + err
    would_flag = removed & (ehull_pred <= 0)
    truly_stable = would_flag & (wbm[TRUTH] <= 0)
    rows.append(dict(model=m, structures=len(wbm), with_prediction=int((~missing).sum()), missing=int(missing.sum()),
                     removed_by_filter=int(removed.sum()), removed_ids=";".join(err[removed].index),
                     removed_errors_eV=";".join(f"{v:+.3f}" for v in err[removed]),
                     max_retained_abs_error_eV=float(kept_err.max()), retained_errors_above_1eV=int((kept_err > 1.0).sum()),
                     removed_would_be_flagged_tau0=int(would_flag.sum()), of_which_truly_stable=int(truly_stable.sum())))
    for mid in err[removed].index:
        removed_rows.append(dict(model=m, material_id=mid, formula=wbm.loc[mid, "formula"], e_form_dft=wbm.loc[mid, EFORM],
                                 e_form_pred=e[mid], error_eV=err[mid], e_hull_dft=wbm.loc[mid, TRUTH], e_hull_pred=ehull_pred[mid]))
    for mid in NAMED:
        if missing[mid]:
            status = "no prediction"
        elif removed[mid]:
            status = "removed by filter (treated as missing)"
        elif ehull_pred[mid] <= 0:
            status = "retained; flagged at tau=0 (" + ("stable" if wbm.loc[mid, TRUTH] <= 0 else "unstable") + ")"
        else:
            status = "retained; not flagged at tau=0"
        named_rows.append(dict(model=m, material_id=mid, formula=wbm.loc[mid, "formula"], e_form_dft=wbm.loc[mid, EFORM],
                               e_form_pred=e[mid], error_eV=err[mid], e_hull_dft=wbm.loc[mid, TRUTH], e_hull_pred=ehull_pred[mid],
                               status=status))
suffix = "" if len(files) == len(FILES) else f"_{len(files)}models"
out = pd.DataFrame(rows); out.to_csv(f"results/exp6_error_filter_audit{suffix}.csv", index=False)
pd.DataFrame(removed_rows).to_csv(f"results/exp6_error_filter_removed{suffix}.csv", index=False)
named = pd.DataFrame(named_rows); named.to_csv(f"results/exp6_named_structures{suffix}.csv", index=False)
print(out[["model", "with_prediction", "missing", "removed_by_filter", "removed_ids", "max_retained_abs_error_eV",
           "removed_would_be_flagged_tau0", "of_which_truly_stable"]].to_string(index=False))
print(f"\nfilter threshold {THRESHOLD} eV/atom; total removed across models: {int(out.removed_by_filter.sum())}; "
      f"largest retained |error|: {out.max_retained_abs_error_eV.max():.2f} eV/atom")
for mid in NAMED:
    print(f"{mid}: formula {wbm.loc[mid, 'formula']}, DFT E_form {wbm.loc[mid, EFORM]:+.3f}, DFT E_hull {wbm.loc[mid, TRUTH]:+.3f} eV/atom")
print(named[["model", "material_id", "e_form_pred", "error_eV", "e_hull_pred", "status"]].to_string(index=False))
