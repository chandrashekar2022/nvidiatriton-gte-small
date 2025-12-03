# Upgrading to GPU and GTE-Large Model

This guide explains all the changes needed to switch from CPU/GTE-Small to GPU/GTE-Large configuration.

## Overview

**Current Setup:**
- Model: `thenlper/gte-small` (384 dimensions, 0.07 GB)
- Hardware: CPU only
- Embedding dimension: 384

**Target Setup:**
- Model: `thenlper/gte-large` (1024 dimensions, 0.67 GB)
- Hardware: GPU
- Embedding dimension: 1024

---

## Required Changes

### 1. Model Configuration (`config.pbtxt`)

**File:** `model_repository/gte-small/config.pbtxt`

**Changes needed:**

```protobuf
name: "gte-large"  # Change model name
backend: "python"
max_batch_size: 0

input [
  {
    name: "text"
    data_type: TYPE_STRING
    dims: [ -1 ]
  }
]

output [
  {
    name: "embeddings"
    data_type: TYPE_FP32
    dims: [ -1, 1024 ]  # Change from 384 to 1024
  }
]

instance_group [
  {
    count: 1
    kind: KIND_GPU  # Change from KIND_CPU to KIND_GPU
  }
]

dynamic_batching {
  max_queue_delay_microseconds: 100
}
```

**Key changes:**
- Line 1: `name: "gte-small"` → `name: "gte-large"`
- Line 17: `dims: [ -1, 384 ]` → `dims: [ -1, 1024 ]`
- Line 24: `kind: KIND_CPU` → `kind: KIND_GPU`

---

### 2. Python Model Implementation (`model.py`)

**File:** `model_repository/gte-small/1/model.py`

**Changes needed:**

```python
# Line 17: Update log message
logger.info("Initializing GTE-large model...")

# Line 20: Update comment
# The model files should be in model_repository/gte-large/1/model/

# Line 22: Update path (if you rename directory)
model_dir = os.path.join(os.path.dirname(__file__), "model")

# Line 35: Change model name
model_name = "thenlper/gte-large"  # Change from "thenlper/gte-small"
```

**Key changes:**
- Line 17: Update initialization log message
- Line 35: `"thenlper/gte-small"` → `"thenlper/gte-large"`

---

### 3. Directory Structure (Optional but Recommended)

**Option A: Rename existing directory**
```bash
cd model_repository
mv gte-small gte-large
```

**Option B: Create new directory**
```bash
cd model_repository
cp -r gte-small gte-large
# Then update config.pbtxt and model.py as above
```

---

### 4. Download Script (`download_model.py`)

**File:** `download_model.py`

**Changes needed:**

```python
def download_gte_large_model():  # Rename function
    """Download GTE-large model to local directory."""
    model_name = "thenlper/gte-large"  # Change model name
    model_dir = Path(__file__).parent / "model_repository" / "gte-large" / "1" / "model"  # Update path
    
    # ... rest of the function stays the same
```

**Key changes:**
- Function name: `download_gte_small_model()` → `download_gte_large_model()`
- Line 12: `"thenlper/gte-small"` → `"thenlper/gte-large"`
- Line 13: Update path to `gte-large`

---

### 5. Docker Startup Script

**File:** `start_triton_cpu.sh` → Rename to `start_triton_gpu.sh`

**Changes needed:**

```bash
#!/bin/bash
# Start Triton server in GPU mode
# Uses custom image with dependencies pre-installed

echo "Starting Triton Inference Server in GPU mode..."
echo "Model repository: ${PWD}/model_repository"
echo ""

# Check if custom image exists
if docker image inspect triton-gte-large:24.12-py3 >/dev/null 2>&1; then
    echo "Using custom image with pre-installed dependencies..."
    IMAGE="triton-gte-large:24.12-py3"
else
    echo "Custom image not found. Using base image..."
    IMAGE="nvcr.io/nvidia/tritonserver:24.12-py3"
fi

# Start container with GPU support
docker run --gpus all --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \
  -v ${PWD}/model_repository:/models \
  ${IMAGE} \
  bash -c "
    if ! python3 -c 'import sentence_transformers' 2>/dev/null; then
      echo 'Installing Python dependencies...'
      pip install --no-cache-dir sentence-transformers torch transformers 'numpy<2.0.0' -q
    fi
    echo 'Starting Triton server...'
    tritonserver --model-repository=/models --model-control-mode=explicit --load-model=gte-large
  "
```

**Key changes:**
- Add `--gpus all` flag to docker run command
- Update image name references to `triton-gte-large`
- Update model name in `--load-model=gte-large`
- Update comments and echo messages

---

### 6. Dockerfile (for Custom Image)

**File:** `Dockerfile`

**No changes needed** - The Dockerfile is model-agnostic. However, if you want to create a GPU-specific image:

```dockerfile
ARG TRITON_VERSION="24.12-py3"
FROM nvcr.io/nvidia/tritonserver:${TRITON_VERSION}

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
        "numpy>=1.21.0,<2.0.0" \
        torch>=1.13.0 \
        transformers>=4.21.0 \
        sentence-transformers>=2.2.0

# Set working directory
WORKDIR /workspace
```

**Note:** The base Triton image already includes CUDA/GPU support, so no additional GPU setup is needed.

---

### 7. Build Image Script

**File:** `build_image.sh`

**Changes needed (optional):**

```bash
#!/bin/bash

IMAGE_NAME="triton-gte-large-gpu"  # Update image name
TRITON_VERSION="24.12-py3"

echo "Building custom Triton Docker image: ${IMAGE_NAME}:${TRITON_VERSION}"

docker build -t ${IMAGE_NAME}:${TRITON_VERSION} \
  --build-arg TRITON_VERSION=${TRITON_VERSION} \
  -f Dockerfile .

echo "Custom Docker image built successfully!"
echo "To run the server, use: ./start_triton_gpu.sh"
```

---

### 8. Client Code (`client.py`)

**File:** `client.py`

**Changes needed:**

```python
def test_gte_large_embeddings(url="localhost:8000", model_name="gte-large"):  # Update function name and default
    """
    Test the GTE-large embedding model on Triton server.
    
    Args:
        url: Triton server URL (default: localhost:8000)
        model_name: Name of the model (default: gte-large)  # Update default
    """
    # ... rest of the function stays the same
    # The embedding dimension check will automatically work with 1024

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "localhost:8000"
    model_name = sys.argv[2] if len(sys.argv) > 2 else "gte-large"  # Update default
    
    print("=" * 60)
    print("GTE-Large Embedding Model - Triton Client Test")  # Update title
    print("=" * 60)
    # ... rest stays the same
```

**Key changes:**
- Function name: `test_gte_small_embeddings` → `test_gte_large_embeddings`
- Default model_name: `"gte-small"` → `"gte-large"`
- Update print statements to reflect "GTE-Large"

**Note:** The client code doesn't need to know the embedding dimension - it will automatically work with 1024 dimensions.

---

### 9. cURL Test Script (`test_curl_simple.sh`)

**File:** `test_curl_simple.sh`

**Changes needed:**

```bash
#!/bin/bash
# Simple curl test for GTE-large model  # Update comment

echo "============================================================"
echo "GTE-Large Embedding Model - cURL Test"  # Update title
echo "============================================================"
# ... rest stays the same, just update model name in curl requests

curl -X POST http://localhost:8000/v2/models/gte-large/infer \  # Update model name
```

**Key changes:**
- Update comments and echo messages
- Update model name in curl URL: `/v2/models/gte-small/infer` → `/v2/models/gte-large/infer`

---

## Step-by-Step Migration

### Step 1: Download GTE-Large Model

```bash
# Update download_model.py as described above, then:
python3 download_model.py
```

Or manually:
```bash
python3 -c "
from sentence_transformers import SentenceTransformer
from pathlib import Path
model = SentenceTransformer('thenlper/gte-large')
model_dir = Path('model_repository/gte-large/1/model')
model_dir.mkdir(parents=True, exist_ok=True)
model.save(str(model_dir))
print(f'Model saved to {model_dir}')
"
```

### Step 2: Update Configuration Files

1. Update `config.pbtxt` (model name, embedding dim, GPU)
2. Update `model.py` (model name in HuggingFace fallback)
3. Rename directory: `mv model_repository/gte-small model_repository/gte-large` (optional)

### Step 3: Update Scripts

1. Update `download_model.py`
2. Create `start_triton_gpu.sh` (copy from `start_triton_cpu.sh` and add `--gpus all`)
3. Update `client.py` (function name and defaults)
4. Update `test_curl_simple.sh` (model name in URLs)

### Step 4: Build Custom Docker Image (Optional)

```bash
# Update build_image.sh, then:
./build_image.sh
```

### Step 5: Start Triton Server

```bash
./start_triton_gpu.sh
```

### Step 6: Test

```bash
# Test with Python client
python3 client.py

# Test with cURL
./test_curl_simple.sh
```

---

## Model Comparison

| Feature | GTE-Small | GTE-Large |
|---------|-----------|-----------|
| **Model Name** | `thenlper/gte-small` | `thenlper/gte-large` |
| **Embedding Dimension** | 384 | 1024 |
| **Model Size** | 0.07 GB | 0.67 GB |
| **Memory (CPU)** | ~200 MB | ~1.5 GB |
| **Memory (GPU)** | ~300 MB | ~2 GB |
| **Inference Speed (CPU)** | Fast | Slower |
| **Inference Speed (GPU)** | Very Fast | Fast |
| **Performance (MTEB)** | 61.36 | 63.13 |

---

## GPU Requirements

- **NVIDIA GPU** with CUDA support
- **Docker with GPU support** (nvidia-docker2 or Docker with GPU runtime)
- **NVIDIA Container Toolkit** installed
- **CUDA drivers** compatible with Triton version

### Verify GPU Access

```bash
# Check if GPU is accessible
nvidia-smi

# Test Docker GPU access
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

---

## Troubleshooting

### Error: "could not select device driver with capabilities: [[gpu]]"

**Solution:** Install NVIDIA Container Toolkit:
```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### Error: "CUDA out of memory"

**Solution:** GTE-Large requires more GPU memory. Options:
- Use a GPU with more memory
- Reduce batch size in `config.pbtxt` (`max_batch_size`)
- Use CPU mode if GPU memory is insufficient

### Model Not Loading

**Check:**
1. Model files exist in `model_repository/gte-large/1/model/`
2. Config file has correct model name: `name: "gte-large"`
3. Embedding dimension matches: `dims: [ -1, 1024 ]`

---

## Performance Tips

1. **Batch Processing:** GTE-Large benefits more from batching on GPU
2. **Dynamic Batching:** Increase `max_queue_delay_microseconds` for better throughput
3. **Multiple Instances:** Use `count: 2` or more in `instance_group` for higher throughput
4. **Mixed Precision:** Consider FP16 for faster inference (requires model quantization)

---

## Summary Checklist

- [ ] Update `config.pbtxt` (name, embedding dim, GPU)
- [ ] Update `model.py` (model name)
- [ ] Download GTE-Large model locally (optional)
- [ ] Create/update `start_triton_gpu.sh` with `--gpus all`
- [ ] Update `client.py` (function name, defaults)
- [ ] Update `test_curl_simple.sh` (model name)
- [ ] Update `download_model.py` (if using)
- [ ] Verify GPU access with `nvidia-smi`
- [ ] Test with client and cURL

---

## Quick Reference

**Model Name:** `thenlper/gte-large`  
**Embedding Dimension:** 1024  
**Config Instance Kind:** `KIND_GPU`  
**Docker Flag:** `--gpus all`  
**Model Directory:** `model_repository/gte-large/1/model/`

