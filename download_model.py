#!/usr/bin/env python3
"""
Download GTE-small model to local filesystem.
"""

import os
from sentence_transformers import SentenceTransformer
from pathlib import Path

def download_gte_small_model():
    """Download GTE-small model to local directory."""
    model_name = "thenlper/gte-small"
    model_dir = Path(__file__).parent / "model_repository" / "gte-small" / "1" / "model"
    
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
    
    return str(model_dir)

if __name__ == "__main__":
    download_gte_small_model()

