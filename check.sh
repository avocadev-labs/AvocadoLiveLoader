#!/bin/zsh
# Runs every check: Python unit tests, then the Swift client built with -warnings-as-errors and its UDP test.
set -euo pipefail
root=${0:A:h}
build=${TMPDIR:-/tmp}/avocado-live-loader-tests
mkdir -p "$build"

python3 "$root/tests/run_python_tests.py"
cp "$root/tests/swift/main.swift" "$build/main.swift"
xcrun swiftc -swift-version 5 -warnings-as-errors -target arm64-apple-macos14.0 -framework AppKit \
  "$build/main.swift" "$root/Swift/LiveDeviceLoader.swift" -o "$build/live-loader-tests" \
  -module-cache-path "$build/module-cache"
"$build/live-loader-tests" "$root"
