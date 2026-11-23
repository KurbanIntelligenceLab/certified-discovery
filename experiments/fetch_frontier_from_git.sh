#!/usr/bin/env bash
# Fetch three of the ten frontier prediction files from the git history of the Matbench Discovery
# repository (GitHub), for environments where figshare is not reachable. Before the leaderboard moved
# its prediction files to figshare (commit 64b0a8bb, 2025-01-31), MACE-MPA-0, DPA3-v1-OpenLAM and
# MatterSim v1 5M were committed to the repository. The git copies carry extra columns and therefore
# differ in size from the figshare files, but they hold the same predictions: with each of them, the
# census columns of Table 1 (all six pool/threshold configurations) reproduce exactly
# (experiments/exp0_census_reproduction.py). The other seven frontier files exist only on figshare.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p ../data/frontier
TMP="$(mktemp -d)"
git clone -q --filter=blob:none --no-checkout https://github.com/janosh/matbench-discovery.git "$TMP/mbd"
cd "$TMP/mbd"
git fetch -q --filter=blob:none origin '+refs/heads/*:refs/remotes/origin/*'
fetch_one () {  # commit  path-in-repo  destination  expected-sha256
  git show "$1:$2" > "$3"
  echo "$4  $3" | sha256sum -c - >/dev/null && echo "fetched $3"
}
D="$OLDPWD/../data/frontier"
fetch_one 29a2026e models/mace/mace-mpa-0/2024-12-09-mace-mpa-0-wbm-IS2RE-FIRE.csv.gz "$D/2024-12-09-discovery.csv.gz" \
  26fe13cc15d995bc5573b7a09973aed0c0482191cf9159cef6cffd00ddeb1ac0
fetch_one fa82d5b0 models/deepmd_dpa3/2025-01-10-dpa3-openlam-discovery.csv.gz "$D/2025-01-10-discovery.csv.gz" \
  b5c54bb0668d78edcad9293f14ebeeb84d7409e4b271ba5f260573e8bc70aff6
fetch_one 9a8aa372 models/mattersim/2024-12-16-mattersim-v1-5M-wbm-IS2RE.csv.gz "$D/2024-12-16-discovery.csv.gz" \
  55adfee37621a2b89a75b8351032316558773cf0ede54a3effaf3608170d9980
cd / && rm -rf "$TMP"
echo "MACE-MPA-0, DPA3-v1-OpenLAM and MatterSim v1 5M are in data/frontier/; run experiments with MODELS=available"
