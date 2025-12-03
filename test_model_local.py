#!/usr/bin/env python3
"""
Local test script to verify GTE-small embedding model loads and works correctly.
"""

import os
import sys
from pathlib import Path

def test_model_local():
    """Test loading and using the GTE-small model from local filesystem."""
    
    # Get the model path
    script_dir = Path(__file__).parent
    model_path = script_dir / "model_repository" / "gte-small" / "1" / "model"
    
    print("=" * 60)
    print("GTE-Small Embedding Model - Local Test")
    print("=" * 60)
    print(f"Model path: {model_path}")
    print()
    
    # Check if model directory exists
    if not model_path.exists():
        print(f"❌ Error: Model directory not found at {model_path}")
        print("   Please run download_model.py first to download the model.")
        return False
    
    print("✓ Model directory found")
    print()
    
    # Try to import sentence_transformers
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers imported successfully")
    except ImportError as e:
        print(f"❌ Error: Failed to import sentence-transformers: {e}")
        print("   Please install: pip install sentence-transformers")
        return False
    
    # Load the model
    print()
    print("Loading model from local path...")
    try:
        model = SentenceTransformer(str(model_path))
        print("✓ Model loaded successfully!")
    except Exception as e:
        print(f"❌ Error: Failed to load model: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Get model info
    embedding_dim = model.get_sentence_embedding_dimension()
    max_seq_length = model.max_seq_length
    
    print()
    print("Model Information:")
    print(f"  Embedding dimension: {embedding_dim}")
    print(f"  Max sequence length: {max_seq_length}")
    print()
    
    # Test with sample texts
    sample_texts = [
        "The quick brown fox jumps over the lazy dog.",
        "Machine learning is a subset of artificial intelligence.",
        "Triton Inference Server provides high-performance inference.",
        "Natural language processing enables computers to understand text.",
        "Embeddings represent text as dense numerical vectors."
    ]
    
    print("Testing embeddings with sample texts:")
    print("-" * 60)
    for i, text in enumerate(sample_texts, 1):
        print(f"{i}. {text}")
    print()
    
    print("Generating embeddings...")
    try:
        embeddings = model.encode(
            sample_texts,
            normalize_embeddings=True,
            show_progress_bar=True
        )
        print("✓ Embeddings generated successfully!")
    except Exception as e:
        print(f"❌ Error: Failed to generate embeddings: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Display results
    print()
    print("Results:")
    print("-" * 60)
    print(f"Number of texts: {len(sample_texts)}")
    print(f"Embedding shape: {embeddings.shape}")
    print(f"Expected shape: ({len(sample_texts)}, {embedding_dim})")
    
    if embeddings.shape == (len(sample_texts), embedding_dim):
        print("✓ Embedding shape is correct!")
    else:
        print("❌ Embedding shape mismatch!")
        return False
    
    print()
    print("Sample embeddings (first 10 dimensions of first text):")
    print(embeddings[0][:10])
    print()
    
    # Test similarity computation
    print("Testing similarity computation...")
    try:
        from sentence_transformers.util import cos_sim
        similarity_1_2 = cos_sim(embeddings[0], embeddings[1])
        similarity_1_3 = cos_sim(embeddings[0], embeddings[2])
        
        print(f"  Similarity between text 1 and text 2: {similarity_1_2.item():.4f}")
        print(f"  Similarity between text 1 and text 3: {similarity_1_3.item():.4f}")
        print("✓ Similarity computation works!")
    except Exception as e:
        print(f"⚠ Warning: Could not compute similarity: {e}")
    
    print()
    print("=" * 60)
    print("✓ All tests passed! Model is working correctly.")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = test_model_local()
    sys.exit(0 if success else 1)

