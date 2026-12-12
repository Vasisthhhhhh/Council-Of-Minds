#!/usr/bin/env bash
set -euo pipefail
python -m uvicorn council.main:app --reload --host 127.0.0.1 --port 8000
