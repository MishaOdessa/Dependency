#!/bin/bash
# Full demo: test repository, three real packages, filter and errors.
# Every graph is saved to the examples/ folder as .dot and .svg files.
# Usage: bash tests/demo.sh   (or ./run.sh without arguments)

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON=${PYTHON:-python3}
MAIN="$ROOT/src/main.py"
TEST_REPO="$ROOT/tests/test_repo.txt"
OUT="$ROOT/examples"
URL=${URL:-https://dl-cdn.alpinelinux.org/alpine/v3.19/main}

run_case() {
    echo "=== $1"
    shift
    echo "\$ main.py $*"
    "$PYTHON" "$MAIN" "$@"
    echo "(exit code: $?)"
    echo
}

mkdir -p "$OUT"

# --- test repository: cycle B <-> D and a diamond through E
run_case "TEST REPO: tree, load order and image for package A" \
    --package A --repo "$TEST_REPO" --test-mode --version 1 \
    --ascii-tree --load-order --output "$OUT/test_A.svg"
run_case "TEST REPO: start inside the cycle (package D)" \
    --package D --repo "$TEST_REPO" --test-mode --version 1 \
    --ascii-tree --output "$OUT/test_D.svg"
run_case "TEST REPO: filter (--filter E)" \
    --package A --repo "$TEST_REPO" --test-mode --version 1 \
    --filter E --ascii-tree --output "$OUT/test_A_filter_E.svg"

# --- three real packages of Alpine v3.19 (main)
run_case "REAL: busybox (one direct dependency)" \
    --package busybox --repo "$URL" --version 1.36.1 \
    --ascii-tree --output "$OUT/busybox.svg"
run_case "REAL: curl (several dependencies)" \
    --package curl --repo "$URL" --version 8.14.1 \
    --ascii-tree --load-order --output "$OUT/curl.svg"
run_case "REAL: nginx (larger graph)" \
    --package nginx --repo "$URL" --version 1.24.0 \
    --ascii-tree --output "$OUT/nginx.svg"
run_case "REAL: curl without so: libraries (--filter so:)" \
    --package curl --repo "$URL" --version 8.14.1 \
    --filter "so:" --ascii-tree --output "$OUT/curl_no_so.svg"

# --- errors
run_case "ERROR: package not found" \
    --package no-such-package --repo "$URL" --version 1
run_case "ERROR: version not found" \
    --package curl --repo "$URL" --version 9.9.9
run_case "ERROR: package is missing" --repo "$URL" --version 1
run_case "ERROR: repo is not an http(s) URL" \
    --package curl --repo ftp://example.org --version 1
run_case "ERROR: test file does not exist" \
    --package A --repo no_such_file.txt --test-mode --version 1
run_case "ERROR: output is not .svg" \
    --package curl --repo "$URL" --version 1 --output pic.png
run_case "ERROR: unknown option" \
    --package curl --repo "$URL" --version 1 --color red
