#!/bin/bash
# Build custom Triton image with dependencies pre-installed

echo "Building custom Triton image with GTE-small dependencies..."
echo ""

docker build -t triton-gte-small:24.12-py3 .

echo ""
echo "✓ Image built successfully!"
echo ""
echo "Image name: triton-gte-small:24.12-py3"
echo ""
echo "You can now start the server quickly with:"
echo "  ./start_triton_cpu.sh"
echo ""
echo "Or manually:"
echo "  docker run --rm -p 8000:8000 -p 8001:8001 -p 8002:8002 \\"
echo "    -v \${PWD}/model_repository:/models \\"
echo "    triton-gte-small:24.12-py3 \\"
echo "    tritonserver --model-repository=/models"

