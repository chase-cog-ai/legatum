#!/bin/sh
# Replays the measurement from the exact source it was run on, then checks the raw rows.
#
# Usage, from the repo root: docs/sim-results/ai-quality/trailing-science/run.sh [OUT_DIR]
#
# The measured source is engine commit ENGINE plus the runner in this directory's PR
# (crates/sim/examples/trailing_science.rs with the SHA-256 below; the whole tree is commit
# 0ad64e2fb147ee17ec3bbec8bd69837a0c4d5eb5). The script checks ENGINE out into its own worktree,
# copies the runner in, refuses to go on if the runner is not the measured one, builds there,
# and ends by checking the raw files against the committed raw.sha256.
set -eu
ENGINE=d85c40ab0dedc8a746e8a0c70afb56a53e360fa7
RUNNER=crates/sim/examples/trailing_science.rs
RUNNER_SHA256=a377b2d5a7acbd14db2c65cf140370da835431e490a7ef71a4bc78da5f66e145
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
OUT=${1:-raw}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
TREE=${TRAILING_SCIENCE_TREE:-$ROOT/target/trailing-science-src}

if ! echo "$RUNNER_SHA256  $ROOT/$RUNNER" | sha256sum -c --quiet -; then
  echo "This checkout's $RUNNER is not the measured runner." >&2
  echo "Restore it first: git fetch origin refs/pull/575/head &&" >&2
  echo "  git checkout 0ad64e2fb147ee17ec3bbec8bd69837a0c4d5eb5 -- $RUNNER" >&2
  exit 1
fi
[ -d "$TREE" ] || git -C "$ROOT" worktree add --detach "$TREE" "$ENGINE"
[ "$(git -C "$TREE" rev-parse HEAD)" = "$ENGINE" ] || { echo "$TREE is not at $ENGINE" >&2; exit 1; }
cp "$ROOT/$RUNNER" "$TREE/$RUNNER"
cd "$TREE"
cargo build --release --locked -p legatum-sim --example trailing_science
BIN=target/release/examples/trailing_science
for block in primary:67001 heldout:167001; do
  name=${block%%:*}; seed=${block##*:}
  $BIN --arm off --arm on:trailing_science_focus=1 --games 300 --seed "$seed" \
    --out "$OUT/seat-$name.jsonl" > "$OUT/seat-$name.log"
  $BIN --arm off --arm on:trailing_science_focus=1 --games 300 --seed "$seed" --all-seats \
    --out "$OUT/all-$name.jsonl" > "$OUT/all-$name.log"
done
cd "$OUT"
sha256sum -c "$HERE/raw.sha256"
