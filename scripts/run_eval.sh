#!/usr/bin/env bash
set -euo pipefail
python -m council.evaluation --dataset configs/evaluation_set.json
