# GTE-Small Embedding Model on Triton Inference Server

This project deploys the `thenlper/gte-small` embedding model using NVIDIA Triton Inference Server with Python backend.

## Overview

- **Model**: `thenlper/gte-small` (General Text Embeddings - Small)
- **Embedding Dimension**: 384
- **Backend**: Python (py3)
- **Framework**: Sentence Transformers

## Prerequisites

- Docker with GPU support (NVIDIA Docker runtime)
- Python 3.8+ (for client)
- `tritonclient` Python package

## Project Structure

```
Chakri/
├── model_repository/
│   └── gte-small/
│       ├── config.pbtxt          # Triton model configuration
│       └── 1/
│           ├── model.py           # Python model implementation
│           ├── requirements.txt   # Python dependencies
│           └── model/             # Local model files (downloaded)
│               ├── config.json
│               ├── pytorch_model.bin
│               ├── tokenizer files...
│               └── ...
├── client.py                      # Sample client for testing
├── download_model.py             # Python script to download model
├── download_model.sh             # Shell script to download model
└── README.md                      # This file
```

## Setup Instructions

### 1. Download Model to Local Filesystem

**Option A: Using Python script**
```bash
pip install sentence-transformers
python3 download_model.py
```

**Option B: Using shell script**
```bash
./download_model.sh
```

This will download the GTE-small model to `model_repository/gte-small/1/model/` directory. The model files will be stored locally and loaded from disk instead of being downloaded dynamically.

### 2. Install Python Client Dependencies

```bash
pip install tritonclient[all]
```

### 3. Pull Triton Docker Image

```bash
# Use a recent version (e.g., 24.12, 25.01, etc.)
docker pull nvcr.io/nvidia/tritonserver:24.12-py3
```

### 4. Start Triton Server

**For systems with GPU:**
```bash
docker run --gpus all --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \
  -v ${PWD}/model_repository:/models \
  nvcr.io/nvidia/tritonserver:24.12-py3 \
  tritonserver --model-repository=/models
```

**For systems without GPU (e.g., macOS):**
```bash
docker run --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \
  -v ${PWD}/model_repository:/models \
  nvcr.io/nvidia/tritonserver:24.12-py3 \
  tritonserver --model-repository=/models
```

Or use the provided script:
```bash
./start_triton_cpu.sh
```

**Note**: If you've downloaded the model locally (step 1), it will load from the filesystem. Otherwise, the model will be downloaded automatically on first load (this may take a few minutes).

### 5. Verify Server is Running

Check the server logs. You should see:
- Model loaded successfully
- Server ready on ports 8000 (HTTP), 8001 (gRPC), 8002 (Metrics)

## Usage

### Test with Python Client

```bash
python client.py
```

Or specify custom server URL:
```bash
python client.py localhost:8000 gte-small
```

### Example HTTP Request

Using `curl`:

```bash
curl -X POST http://localhost:8000/v2/models/gte-small/infer \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": [
      {
        "name": "text",
        "shape": [2],
        "datatype": "BYTES",
        "data": ["Hello world", "This is a test"]
      }
    ],
    "outputs": [
      {
        "name": "embeddings"
      }
    ]
  }'
```

### Example Python Code

```python
import numpy as np
import tritonclient.http as httpclient

# Create client
client = httpclient.InferenceServerClient(url="localhost:8000")

# Prepare inputs
texts = ["Hello world", "Machine learning"]
input_data = np.array([t.encode('utf-8') for t in texts], dtype=object)

inputs = [httpclient.InferInput("text", [len(texts)], "BYTES")]
inputs[0].set_data_from_numpy(input_data)

# Prepare outputs
outputs = [httpclient.InferRequestedOutput("embeddings")]

# Run inference
response = client.infer("gte-small", inputs, outputs=outputs)
embeddings = response.as_numpy("embeddings")

print(f"Embeddings shape: {embeddings.shape}")
print(f"First embedding (first 10 dims): {embeddings[0][:10]}")
```

## Model Configuration

The model is configured in `model_repository/gte-small/config.pbtxt`:

- **Backend**: Python
- **Input**: Text as BYTES (variable length)
- **Output**: Embeddings as FP32 (384 dimensions)
- **Instance Group**: 1 GPU instance
- **Dynamic Batching**: Enabled (max queue delay: 100μs)

## Troubleshooting

### Model Not Loading

1. Check Triton server logs for errors
2. Verify model repository path is correct
3. **If using local model files**: Ensure the model was downloaded to `model_repository/gte-small/1/model/` directory
4. **Python dependencies not installed**: The Triton container needs Python dependencies. Use the provided script which installs them automatically:
   ```bash
   ./start_triton_cpu.sh
   ```
   
   Or install manually:
   ```bash
   docker run --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \
     -v ${PWD}/model_repository:/models \
     nvcr.io/nvidia/tritonserver:24.12-py3 \
     bash -c "pip install sentence-transformers torch transformers 'numpy<2.0.0' && tritonserver --model-repository=/models"
   ```

### Model Download Issues

If the model download fails:
- Check internet connection
- Verify HuggingFace access (some models may require authentication)
- Try downloading manually using the download scripts provided

### GPU Not Available

If you don't have GPU support, modify `config.pbtxt` to use CPU:
```protobuf
instance_group [
  {
    count: 1
    kind: KIND_CPU
  }
]
```

### Port Already in Use

Change the port mappings:
```bash
docker run --gpus all --rm -p 9000:8000 -p 9001:8001 -p 9002:8002 ...
```

## Model Information

- **Model Card**: [thenlper/gte-small on HuggingFace](https://huggingface.co/thenlper/gte-small)
- **Embedding Dimension**: 384
- **Max Sequence Length**: 512 tokens
- **Model Size**: ~33M parameters

## Performance Notes

- First request may be slower due to model loading
- Subsequent requests benefit from model caching
- Dynamic batching improves throughput for multiple concurrent requests

## License

The GTE-small model is licensed under Apache 2.0. Please refer to the model's HuggingFace page for details.

