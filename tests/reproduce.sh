#!/bin/bash
set -eu
bash build.sh
python3 tests/check.py
sha256sum -c deps/firmware.sha256
timeout 20 python3 experiment.py
sha256sum -c deps/events.sha256
python3 tests/guest.py
timeout 90 python3 live.py
sha256sum -c deps/live.sha256
python3 build.py
if [ "${1:-}" = "--browser" ];then bash tests/webcheck.sh;fi
