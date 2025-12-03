import triton_python_backend_utils as pb_utils
import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)


class TritonPythonModel:
    """Triton Python model for GTE-small embedding model."""

    def initialize(self, args):
        """
        Initialize the model instance.
        This method is called once when the model is being loaded.
        """
        logger.info("Initializing GTE-small model...")
        
        # Get the model directory path
        # The model files should be in model_repository/gte-small/1/model/
        import os
        model_dir = os.path.join(os.path.dirname(__file__), "model")
        
        # Check if local model exists, otherwise fall back to HuggingFace
        if os.path.exists(model_dir) and os.path.isdir(model_dir):
            logger.info(f"Loading model from local path: {model_dir}")
            try:
                self.model = SentenceTransformer(model_dir)
                logger.info(f"Successfully loaded model from local path")
            except Exception as e:
                logger.error(f"Failed to load model from local path: {str(e)}")
                raise
        else:
            # Fallback to HuggingFace if local model not found
            model_name = "thenlper/gte-small"
            logger.warning(f"Local model not found at {model_dir}, downloading from HuggingFace: {model_name}")
            try:
                self.model = SentenceTransformer(model_name)
                logger.info(f"Successfully loaded model from HuggingFace: {model_name}")
            except Exception as e:
                logger.error(f"Failed to load model {model_name}: {str(e)}")
                raise
        
        # Get model info
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        logger.info(f"Model embedding dimension: {self.embedding_dim}")

    def execute(self, requests):
        """
        Execute inference requests.
        
        Args:
            requests: List of pb_utils.InferenceRequest objects
            
        Returns:
            List of pb_utils.InferenceResponse objects
        """
        responses = []
        
        for request in requests:
            # Get input tensor
            input_tensor = pb_utils.get_input_tensor_by_name(request, "text")
            
            if input_tensor is None:
                error_response = pb_utils.InferenceResponse(
                    error=pb_utils.TritonError("Input tensor 'text' not found")
                )
                responses.append(error_response)
                continue
            
            # Convert input to list of strings
            # Server handles all conversions - clients can send BYTES naturally
            input_texts = []
            input_data = input_tensor.as_numpy()
            
            # Handle different input formats from clients
            if input_data.dtype == object:
                # Object array (bytes/strings) - most common for BYTES input
                for item in input_data:
                    if isinstance(item, bytes):
                        text = item.decode('utf-8')
                    elif isinstance(item, str):
                        text = item
                    else:
                        text = str(item)
                    input_texts.append(text)
            elif input_data.dtype == np.uint8 or input_data.dtype == np.int8:
                # UINT8/INT8 array - decode as bytes (server handles conversion)
                # For variable length strings, decode the entire array as UTF-8
                try:
                    text = input_data.tobytes().decode('utf-8')
                    input_texts.append(text)
                except:
                    # If that fails, try with error handling
                    text = input_data.tobytes().decode('utf-8', errors='ignore')
                    input_texts.append(text)
            else:
                # Fallback: convert to string
                if input_data.ndim == 0:
                    input_texts.append(str(input_data))
                else:
                    input_texts = [str(item) for item in input_data]
            
            try:
                # Generate embeddings
                embeddings = self.model.encode(
                    input_texts,
                    normalize_embeddings=True,
                    show_progress_bar=False
                )
                
                # Convert to numpy array if not already
                if not isinstance(embeddings, np.ndarray):
                    embeddings = np.array(embeddings, dtype=np.float32)
                else:
                    embeddings = embeddings.astype(np.float32)
                
                # Create output tensor
                output_tensor = pb_utils.Tensor(
                    "embeddings",
                    embeddings
                )
                
                # Create inference response
                response = pb_utils.InferenceResponse(
                    output_tensors=[output_tensor]
                )
                responses.append(response)
                
            except Exception as e:
                logger.error(f"Error during inference: {str(e)}")
                error_response = pb_utils.InferenceResponse(
                    error=pb_utils.TritonError(f"Inference error: {str(e)}")
                )
                responses.append(error_response)
        
        return responses

    def finalize(self):
        """
        Clean up model resources.
        This method is called once when the model is being unloaded.
        """
        logger.info("Finalizing GTE-small model...")
        # Clean up if needed
        if hasattr(self, 'model'):
            del self.model

