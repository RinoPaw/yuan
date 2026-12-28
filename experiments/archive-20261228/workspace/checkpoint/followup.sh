#!/bin/sh
set -eu
python3 -B returns.py > returns.log
python3 -B tailcheck.py > tail.json
