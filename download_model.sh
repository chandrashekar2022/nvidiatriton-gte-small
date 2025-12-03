#!/bin/bash
# Download GTE-small model to local filesystem

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL_DIR="${SCRIPT_DIR}/model_repository/gte-small/1/model"

echo "Downloading GTE-small model..."
echo "Target directory: ${MODEL_DIR}"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found"
    exit 1
fi

# Install sentence-transformers if not available
if ! python3 -c "import sentence_transformers" 2>/dev/null; then
    echo "Installing sentence-transformers..."
    pip3 install sentence-transformers
fi

# Run download script
python3 << EOF
import os
from sentence_transformers import SentenceTransformer
from pathlib import Path

model_name = "thenlper/gte-small"
model_dir = Path("${MODEL_DIR}")

print(f"Downloading model: {model_name}")
print(f"Target directory: {model_dir}")

# Create directory if it doesn't exist
model_dir.mkdir(parents=True, exist_ok=True)

# Download and save model
print("Loading model from HuggingFace...")
model = SentenceTransformer(model_name)

print(f"Saving model to {model_dir}...")
model.save(str(model_dir))

print(f"✓ Model saved successfully!")
print(f"  Location: {model_dir}")
print(f"  Embedding dimension: {model.get_sentence_embedding_dimension()}")
EOF

echo ""
echo "Model download complete!"

