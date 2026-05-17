#!/usr/bin/env bash
# Render backend build script (Linux)
set -euo pipefail

echo "=== News AI Backend Build ==="
pip install --upgrade pip setuptools wheel
pip install --no-cache-dir -r backend/requirements.txt

echo "=== Pre-caching DistilBERT (CPU) ==="
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-/opt/render/project/src/.cache/huggingface}"
export HF_HOME="${HF_HOME:-$TRANSFORMERS_CACHE}"
mkdir -p "$TRANSFORMERS_CACHE"

python -c "
from transformers import pipeline
pipeline(
    'sentiment-analysis',
    model='distilbert-base-uncased-finetuned-sst-2-english',
    device=-1,
)
print('Model cached OK')
"

echo "=== Build complete ==="
