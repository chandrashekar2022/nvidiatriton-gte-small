#!/usr/bin/env python3
"""
Sample client for testing GTE-small embedding model on Triton Inference Server.
"""

import numpy as np
import tritonclient.http as httpclient
from tritonclient.utils import triton_to_np_dtype
import sys


def test_gte_small_embeddings(url="localhost:8000", model_name="gte-small"):
    """
    Test the GTE-small embedding model on Triton server.
    
    Args:
        url: Triton server URL (default: localhost:8000)
        model_name: Name of the model (default: gte-small)
    """
    # Create Triton client
    try:
        client = httpclient.InferenceServerClient(url=url, verbose=False)
    except Exception as e:
        print(f"Failed to create Triton client: {e}")
        return
    
    # Check if server is ready
    if not client.is_server_ready():
        print("Server is not ready. Please check if Triton server is running.")
        return
    
    # Check if model is ready
    if not client.is_model_ready(model_name):
        print(f"Model '{model_name}' is not ready. Please check the model repository.")
        return
    
    print(f"✓ Server is ready")
    print(f"✓ Model '{model_name}' is ready")
    print()
    
    # Sample texts to embed
    sample_texts = [
        "The quick brown fox jumps over the lazy dog.",
        "Machine learning is a subset of artificial intelligence.",
        "Triton Inference Server provides high-performance inference."
    ]
    
    print("Sample texts to embed:")
    for i, text in enumerate(sample_texts, 1):
        print(f"  {i}. {text}")
    print()
    
    # Prepare inputs - clients send text as STRING (Triton TYPE_STRING accepts both STRING and BYTES)
    inputs = []
    # For TYPE_STRING, we can send strings directly or as bytes
    input_data = np.array([text for text in sample_texts], dtype=object)
    
    inputs.append(
        httpclient.InferInput("text", [len(sample_texts)], "BYTES")
    )
    inputs[0].set_data_from_numpy(input_data)
    
    # Prepare outputs
    outputs = []
    outputs.append(httpclient.InferRequestedOutput("embeddings"))
    
    # Perform inference
    print("Sending inference request...")
    try:
        response = client.infer(model_name, inputs, outputs=outputs)
        
        # Get results
        embeddings = response.as_numpy("embeddings")
        
        print("✓ Inference successful!")
        print()
        print(f"Embedding shape: {embeddings.shape}")
        print(f"Number of texts: {len(sample_texts)}")
        print(f"Embedding dimension: {embeddings.shape[1]}")
        print()
        
        # Display sample embeddings
        print("Sample embeddings (first 10 dimensions of first text):")
        print(embeddings[0][:10])
        print()
        
        # Compute similarity between first two texts
        if len(sample_texts) >= 2:
            similarity = np.dot(embeddings[0], embeddings[1])
            print(f"Cosine similarity between text 1 and text 2: {similarity:.4f}")
        
        return embeddings
        
    except Exception as e:
        print(f"✗ Inference failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # Allow custom URL and model name via command line
    url = sys.argv[1] if len(sys.argv) > 1 else "localhost:8000"
    model_name = sys.argv[2] if len(sys.argv) > 2 else "gte-small"
    
    print("=" * 60)
    print("GTE-Small Embedding Model - Triton Client Test")
    print("=" * 60)
    print(f"Server URL: {url}")
    print(f"Model Name: {model_name}")
    print("=" * 60)
    print()
    
    test_gte_small_embeddings(url, model_name)

