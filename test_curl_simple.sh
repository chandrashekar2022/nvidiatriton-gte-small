#!/bin/bash
# Simple curl test for GTE-small model
# Clients can send text naturally as BYTES - server handles all conversion

echo "============================================================"
echo "GTE-Small Embedding Model - cURL Test"
echo "============================================================"
echo ""

# Test 1: Single text
echo "Test 1: Single text embedding"
echo "Text: 'Hello world'"
echo ""

curl -X POST http://localhost:8000/v2/models/gte-small/infer \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": [
      {
        "name": "text",
        "shape": [1],
        "datatype": "BYTES",
        "data": ["Hello world"]
      }
    ],
    "outputs": [
      {
        "name": "embeddings"
      }
    ]
  }' | python3 -m json.tool

echo ""
echo "============================================================"
echo ""

# Test 2: Multiple texts
echo "Test 2: Multiple texts (batch)"
echo "Texts: 'Machine learning', 'Triton Inference Server'"
echo ""

curl -X POST http://localhost:8000/v2/models/gte-small/infer \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": [
      {
        "name": "text",
        "shape": [2],
        "datatype": "BYTES",
        "data": ["Machine learning", "Triton Inference Server"]
      }
    ],
    "outputs": [
      {
        "name": "embeddings"
      }
    ]
  }' | python3 -m json.tool

echo ""
echo "============================================================"
echo "Test completed!"
