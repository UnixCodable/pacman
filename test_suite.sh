#!/usr/bin/env bash

set -u

cd "$(dirname "$0")"

failures=0

run_check() {
    local label="$1"
    shift

    printf '\n==> %s\n' "$label"
    if "$@"; then
        printf 'PASS: %s\n' "$label"
    else
        local status=$?
        printf 'FAIL: %s (exit %s)\n' "$label" "$status"
        failures=$((failures + 1))
    fi
}

run_check "Automated tests" uv run --no-sync python -m pytest -q tests
run_check "Lint and type checks" uv run --no-sync make lint

if (( failures > 0 )); then
    printf '\nTest suite failed: %s check(s) failed.\n' "$failures"
    exit 1
fi

printf '\nAll test suite checks passed.\n'
