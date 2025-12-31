"""
Module for managing Qdrant vector database operations.
"""
from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any, Optional, Union
import logging
import uuid
from datetime import datetime


class Storage:
    """
    Manages Qdrant vector database operations for storing embeddings.
    """

    def __init__(self, url: str, api_key: str, collection_name: str = "document_embeddings"):
        """
        Initialize the storage with Qdrant connection details.

        Args:
            url: Qdrant cluster URL
            api_key: Qdrant API key
            collection_name: Name of the collection to use
        """
        self.client = QdrantClient(url=url, api_key=api_key, prefer_grpc=True)
        self.collection_name = collection_name
        self.logger = logging.getLogger(__name__)

        # Create collection if it doesn't exist
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        """
        Check if the collection exists, and create it if it doesn't.
        """
        try:
            # Try to get collection info
            self.client.get_collection(self.collection_name)
            self.logger.info(f"Collection '{self.collection_name}' already exists")
        except Exception:
            # Collection doesn't exist, create it
            self.logger.info(f"Creating collection '{self.collection_name}'")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=768,  # Default size for Cohere embeddings
                    distance=models.Distance.COSINE
                )
            )
            self.logger.info(f"Collection '{self.collection_name}' created successfully")

    def store_embeddings(self, chunks: List[Dict[str, Any]]) -> bool:
        """
        Store a list of text chunks with embeddings in Qdrant.

        Args:
            chunks: List of chunks with 'content', 'embedding', and other metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            points = []
            for chunk in chunks:
                # Generate a unique ID for this chunk
                point_id = str(uuid.uuid4())

                # Prepare the payload with metadata
                payload = {
                    "content": chunk.get('content', ''),
                    "source_url": chunk.get('source_url', ''),
                    "document_title": chunk.get('metadata', {}).get('title', ''),
                    "chunk_index": chunk.get('chunk_index', 0),
                    "total_chunks": chunk.get('total_chunks', 1),
                    "headings": chunk.get('metadata', {}).get('headings', []),
                    "created_at": datetime.utcnow().isoformat(),
                    "word_count": len(chunk.get('content', '').split()),
                    "hash": hash(chunk.get('content', '')) if chunk.get('content') else 0
                }

                # Add the point to the list
                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=chunk.get('embedding', []),
                        payload=payload
                    )
                )

            # Upload points to Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            self.logger.info(f"Successfully stored {len(points)} embeddings in collection '{self.collection_name}'")
            return True

        except Exception as e:
            self.logger.error(f"Error storing embeddings: {str(e)}")
            return False

    def search_similar(self, query_embedding: List[float], top_k: int = 5,
                     filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search for similar chunks based on embedding similarity.

        Args:
            query_embedding: Embedding vector to search for similarity
            top_k: Number of results to return
            filters: Optional filters to apply to the search

        Returns:
            List of similar chunks with their similarity scores
        """
        try:
            # Prepare filters if provided
            qdrant_filters = None
            if filters:
                filter_conditions = []
                for key, value in filters.items():
                    if key == "source_url":
                        filter_conditions.append(
                            models.FieldCondition(
                                key="source_url",
                                match=models.MatchValue(value=value)
                            )
                        )
                    elif key == "document_title":
                        filter_conditions.append(
                            models.FieldCondition(
                                key="document_title",
                                match=models.MatchValue(value=value)
                            )
                        )

                if filter_conditions:
                    qdrant_filters = models.Filter(
                        must=filter_conditions
                    )

            # Perform the search
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                query_filter=qdrant_filters
            )

            # Format results
            results = []
            for hit in search_results:
                results.append({
                    'id': hit.id,
                    'content': hit.payload.get('content', ''),
                    'source_url': hit.payload.get('source_url', ''),
                    'document_title': hit.payload.get('document_title', ''),
                    'chunk_index': hit.payload.get('chunk_index', 0),
                    'similarity_score': hit.score,
                    'created_at': hit.payload.get('created_at', '')
                })

            return results

        except Exception as e:
            self.logger.error(f"Error searching for similar embeddings: {str(e)}")
            return []

    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific chunk by its ID.

        Args:
            chunk_id: ID of the chunk to retrieve

        Returns:
            Chunk data or None if not found
        """
        try:
            records = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[chunk_id]
            )

            if records:
                record = records[0]
                return {
                    'id': record.id,
                    'content': record.payload.get('content', ''),
                    'source_url': record.payload.get('source_url', ''),
                    'document_title': record.payload.get('document_title', ''),
                    'chunk_index': record.payload.get('chunk_index', 0),
                    'total_chunks': record.payload.get('total_chunks', 1),
                    'headings': record.payload.get('headings', []),
                    'created_at': record.payload.get('created_at', ''),
                    'word_count': record.payload.get('word_count', 0)
                }

            return None

        except Exception as e:
            self.logger.error(f"Error retrieving chunk {chunk_id}: {str(e)}")
            return None

    def delete_collection(self) -> bool:
        """
        Delete the entire collection (use with caution!).

        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.delete_collection(self.collection_name)
            self.logger.info(f"Collection '{self.collection_name}' deleted")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting collection: {str(e)}")
            return False

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.

        Returns:
            Dictionary with collection information
        """
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                'name': collection_info.config.params.vectors.size,
                'vector_size': collection_info.config.params.vectors.size,
                'distance': collection_info.config.params.vectors.distance,
                'point_count': collection_info.points_count
            }
        except Exception as e:
            self.logger.error(f"Error getting collection info: {str(e)}")
            return {}