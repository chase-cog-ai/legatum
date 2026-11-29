#!/bin/sh
# Reproduces the four blocks; run from the repo root after
# Usage: docs/sim-results/ai-quality/trailing-science/run.sh [OUT_DIR]
#   cargo build --release -p legatum-sim --example trailing_science
set -e
OUT=${1:-raw}
BIN=target/release/examples/trailing_science
mkdir -p "$OUT"
for block in primary:67001 heldout:167001; do
  name=${block%%:*}; seed=${block##*:}
  $BIN --arm off --arm on:trailing_science_focus=1 --games 300 --seed "$seed" \
    --out "$OUT/seat-$name.jsonl" > "$OUT/seat-$name.log"
  $BIN --arm off --arm on:trailing_science_focus=1 --games 300 --seed "$seed" --all-seats \
    --out "$OUT/all-$name.jsonl" > "$OUT/all-$name.log"
done
