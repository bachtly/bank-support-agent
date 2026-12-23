#!/usr/bin/env bash
# Fetches tau2-bench's data/tau2 folder at v2.0.0 (sparse, shallow) so running
# the benchmark doesn't require a full clone of the tau2-bench repo (~900MB).
set -euo pipefail

BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="$BENCH_DIR/.tau2-data"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git clone --depth 1 --filter=blob:none --sparse --branch v2.0.0 \
    https://github.com/sierra-research/tau2-bench "$TMP"
git -C "$TMP" sparse-checkout set data/tau2

rm -rf "$TARGET"
mkdir -p "$TARGET/tau2"
cp -R "$TMP/data/tau2/." "$TARGET/tau2/"

echo "tau2 data fetched to $TARGET"
