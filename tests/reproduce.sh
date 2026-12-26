#!/bin/bash
set -eu
bash build.sh
python3 tests/check.py
sha256sum -c deps/firmware.sha256
timeout 20 python3 experiment.py
sha256sum -c deps/events.sha256
