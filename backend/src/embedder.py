"""
Module for integrating with Cohere API to generate embeddings.
"""
import cohere
from typing import List, Dict, Any, Optional
import logging
import time
from .utils.retry import retry_with_backoff


class Embedder:
    """
    Integrates with Cohere API to generate embeddings for text chunks.
    """

    def __init__(self, api_key: str, model: str = "embed-multilingual-v2.0",
                 max_retries: int = 3, batch_size: int = 96):
        """
        Initialize the embedder with Cohere API key and settings.

        Args:
            api_key: Cohere API key
            model: Cohere embedding model to use
            max_retries: Maximum number of retry attempts for API calls
            batch_size: Maximum number of texts to embed in a single API call
        """
        self.client = cohere.Client(api_key)
        self.model = model
        self.max_retries = max_retries
        self.batch_size = min(batch_size, 96)  # Cohere's max batch size is 96
        self.logger = logging.getLogger(__name__)

    @retry_with_backoff()
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        # Break into batches to respect API limits
        all_embeddings = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            response = self.client.embed(
                texts=batch,
                model=self.model
            )
            batch_embeddings = [embedding for embedding in response.embeddings]
            all_embeddings.extend(batch_embeddings)

        return all_embeddings

    def embed_single_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        if not text:
            return []

        embeddings = self.embed_texts([text])
        return embeddings[0] if embeddings else []

    def embed_chunks(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Embed a list of text chunks and add embeddings to each chunk.

        Args:
            chunks: List of text chunks (dictionaries with 'content' key)

        Returns:
            List of chunks with embeddings added
        """
        if not chunks:
            return []

        # Extract text content from chunks
        texts = [chunk.get('content', '') for chunk in chunks]

        # Generate embeddings
        embeddings = self.embed_texts(texts)

        # Add embeddings to chunks
        result_chunks = []
        for i, chunk in enumerate(chunks):
            chunk_copy = chunk.copy()
            if i < len(embeddings):
                chunk_copy['embedding'] = embeddings[i]
            else:
                chunk_copy['embedding'] = []  # Fallback for failed embeddings
            result_chunks.append(chunk_copy)

        return result_chunks

    def get_embedding_dimensions(self) -> int:
        """
        Get the dimension of the embeddings produced by this model.
        This is done by embedding a sample text and checking the length.

        Returns:
            Number of dimensions in the embedding vectors
        """
        try:
            sample_embedding = self.embed_single_text("sample text for dimension check")
            return len(sample_embedding) if sample_embedding else 0
        except Exception as e:
            self.logger.error(f"Error getting embedding dimensions: {str(e)}")
            return 0