#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# Run in a disposable checkout. Existing settings, SDK, and build output are never overwritten.
for p in oap-sdk dist bench/.data/cluster_themes; do
  if [ -e "$p" ]; then echo "Clean checkout required: $p exists" >&2; exit 1; fi
done
BENCH_RENDER_TCP=8079 BENCH_LAYER_CAP=8 BENCH_PORT=8078 node bench/server.js cluster_themes > /tmp/bmw-individual-bench-$$.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; rm -rf oap-sdk dist bench/.data/cluster_themes' EXIT
sleep 3
python3 individual/bench_capture.py "${1:-individual/bench-output}"
