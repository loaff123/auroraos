#!/bin/bash
set -eu
ulimit -c 0
mkdir -p experiments dist
for f in kernel/first kernel/start kernel/experiment user/work user/spinner user/fault; do
 python3 src/assemble.py "$f.S" "dist/${f#*/}.bin"
done
python3 src/link.py
timeout 4 python3 src/board.py dist/start.bin dist/init.pack >experiments/uart.log
cat experiments/uart.log
for f in kernel/live user/logger user/compute user/gauge user/intruder user/idle; do
 python3 src/assemble.py "$f.S" "dist/${f#*/}.bin"
done
