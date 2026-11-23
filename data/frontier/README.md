Place the ten frontier models' Matbench Discovery discovery prediction files here, under the
file names listed in `experiments/frontier_pred_files.json` (for example
`2024-12-09-discovery.csv.gz` for MACE-MPA-0). `experiments/fetch_frontier.sh` does this
automatically where figshare is reachable. Where it is not, `experiments/fetch_frontier_from_git.sh`
retrieves the MACE-MPA-0, DPA3-v1-OpenLAM and MatterSim v1 5M files from the Matbench Discovery
repository history (commits 29a2026e, fa82d5b0, 9a8aa372); these copies carry extra columns and
differ in size from the figshare files but contain the same predictions (the census columns of
Table 1 reproduce exactly for each of them). Keep the files from the run of record
(`~/.cache/matbench-discovery/models/<model>/...`) if available.
