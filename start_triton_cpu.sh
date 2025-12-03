#!/bin/bash
# Start Triton server in CPU mode (for macOS/without GPU)
# Uses custom image with dependencies pre-installed

echo "Starting Triton Inference Server in CPU mode..."
echo "Model repository: ${PWD}/model_repository"
echo ""

# Check if custom image exists, if not, use base image and install on-the-fly
if docker image inspect triton-gte-small:24.12-py3 >/dev/null 2>&1; then
    echo "Using custom image with pre-installed dependencies..."
    IMAGE="triton-gte-small:24.12-py3"
else
    echo "Custom image not found. Using base image (will install dependencies on first run)..."
    echo "To build custom image: ./build_image.sh"
    IMAGE="nvcr.io/nvidia/tritonserver:24.12-py3"
fi

# Start container
docker run --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \
  -v ${PWD}/model_repository:/models \
  ${IMAGE} \
  bash -c "
    if ! python3 -c 'import sentence_transformers' 2>/dev/null; then
      echo 'Installing Python dependencies...'
      pip install --no-cache-dir sentence-transformers torch transformers 'numpy<2.0.0' -q
    fi
    echo 'Starting Triton server...'
    tritonserver --model-repository=/models --model-control-mode=explicit --load-model=gte-small
  "
