# Custom Triton Inference Server image with GTE-small dependencies pre-installed
FROM nvcr.io/nvidia/tritonserver:24.12-py3

# Install Python dependencies for GTE-small embedding model
# Using --no-cache-dir to reduce image size
# Installing in a single RUN to reduce layers
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
        "numpy>=1.21.0,<2.0.0" \
        torch>=1.13.0 \
        transformers>=4.21.0 \
        sentence-transformers>=2.2.0

# Set working directory
WORKDIR /workspace

# The model repository will be mounted at runtime
# No need to copy files here - they'll be mounted via volume

