#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: bash scripts/collect_o3_trace.sh /path/to/gem5.opt /path/to/binary [extra args...]"
  exit 1
fi

GEM5_BIN="$1"
BINARY="$2"
shift 2

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

"$GEM5_BIN" \
  --debug-flags=O3PipeView \
  --debug-file=trace.out \
  "$ROOT_DIR/run_ilp.py" \
  --binary "$BINARY" \
  --issue-width 1 \
  --branch-predictor tournament

python3 util/o3-pipeview.py -o pipeview.out m5out/trace.out || \
python3 util/o3-pipeview.py -c 500 -o pipeview.out m5out/trace.out

echo "Wrote pipeview.out"
