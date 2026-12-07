#!/bin/sh
set -eu

cd /app

EMBEDDINGS='artifacts/embeddings/verse_embeddings.npy'
METADATA='artifacts/embeddings/verse_metadata.csv'

if [ ! -f "$EMBEDDINGS" ] || [ ! -f "$METADATA" ]; then
    echo 'Building missing GitaSage assets...'
    python scripts/build_assets.py
fi

exec python -m gitasage.cli
