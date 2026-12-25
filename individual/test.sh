#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -e oap-sdk ] || [ -e dist ]; then
  echo "Run in a clean checkout (no oap-sdk or dist). Refusing to overwrite." >&2; exit 1
fi
trap 'rm -rf oap-sdk dist' EXIT
mkdir oap-sdk
printf "'use strict';\n// BENCH_STUB\nthrow new Error('BENCH_STUB oap-sdk');\n" > oap-sdk/index.js
printf '{"name":"oap-sdk","version":"0.0.0-bench-stub","main":"index.js"}\n' > oap-sdk/package.json
python3 kit/tools/build.py rb_apex
node --check shared/hud.js
node --check shared/shaders.js
node --check kit/runtime/car.js
node individual/test.js

node individual/poll_test.js
