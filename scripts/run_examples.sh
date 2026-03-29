#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: bash scripts/run_examples.sh /path/to/gem5.opt /path/to/package_root"
  exit 1
fi

GEM5_BIN="$1"
ROOT_DIR="$2"

echo "== Baseline =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/hello" \
  --issue-width 1 \
  --branch-predictor local

python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt

echo "== Branch predictor comparison: local =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/branchy" \
  --issue-width 1 \
  --branch-predictor local
python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt

echo "== Branch predictor comparison: tournament =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/branchy" \
  --issue-width 1 \
  --branch-predictor tournament
python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt

echo "== Superscalar width 1 =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/ilp_mix" \
  --issue-width 1 \
  --branch-predictor tournament
python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt

echo "== Superscalar width 4 =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/ilp_mix" \
  --issue-width 4 \
  --branch-predictor tournament
python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt

echo "== SMT =="
"$GEM5_BIN" "$ROOT_DIR/run_ilp.py" \
  --binary "$ROOT_DIR/workloads/bin/branchy" \
  --binary2 "$ROOT_DIR/workloads/bin/ilp_mix" \
  --num-threads 2 \
  --issue-width 2 \
  --branch-predictor tournament
python3 "$ROOT_DIR/scripts/parse_stats.py" m5out/stats.txt
