#!/usr/bin/env bash

set -o pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd -- "$script_dir/../.." && pwd)"
log_dir="$repo_root/test-results"
run_timestamp="$(date +%Y-%m-%d_%H-%M-%S)"
log_file="$log_dir/backend-tests-$run_timestamp.log"

mkdir -p "$log_dir"
cd "$repo_root/backend"

PYTHONUTF8=1 uv run bash scripts/test.sh 2>&1 | tee "$log_file"
