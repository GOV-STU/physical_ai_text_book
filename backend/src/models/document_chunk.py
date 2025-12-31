"""
Data model for representing a document chunk with associated metadata and embedding.
"""
from dataclasses import dataclass
from typing import Dict, Any, List
from datetime import datetime


@dataclass
class DocumentChunk:
    """
    Represents a segment of text extracted from a crawled URL, with associated metadata and embedding vector.
    """
    id: str
    content: str
    source_url: str
    embedding: List[float]
    chunk_index: int
    total_chunks: int
    metadata: Dict[str, Any]
    created_at: datetime

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the DocumentChunk to a dictionary.

        Returns:
            Dictionary representation of the DocumentChunk
        """
        return {
            'id': self.id,
            'content': self.content,
            'source_url': self.source_url,
            'embedding': self.embedding,
            'chunk_index': self.chunk_index,
            'total_chunks': self.total_chunks,
            'metadata': self.metadata,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentChunk':
        """
        Create a DocumentChunk from a dictionary.

        Args:
            data: Dictionary with DocumentChunk data

        Returns:
            DocumentChunk instance
        """
        # Handle datetime conversion
        created_at = data.get('created_at', datetime.utcnow())
        if isinstance(created_at, str):
            try:
                created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            except ValueError:
                created_at = datetime.utcnow()

        return cls(
            id=data.get('id', ''),
            content=data.get('content', ''),
            source_url=data.get('source_url', ''),
            embedding=data.get('embedding', []),
            chunk_index=data.get('chunk_index', 0),
            total_chunks=data.get('total_chunks', 0),
            metadata=data.get('metadata', {}),
            created_at=created_at
        )

    def get_content_length(self) -> int:
        """
        Get the length of the content.

        Returns:
            Length of the content string
        """
        return len(self.content)

    def get_word_count(self) -> int:
        """
        Get the word count of the content.

        Returns:
            Number of words in the content
        """
        return len(self.content.split())

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of the embedding vector.

        Returns:
            Number of dimensions in the embedding vector
        """
        return len(self.embedding) if self.embedding else 0

    def is_valid(self) -> bool:
        """
        Check if the DocumentChunk is valid.

        Returns:
            True if the DocumentChunk has valid data, False otherwise
        """
        return (
            bool(self.id) and
            bool(self.content) and
            bool(self.source_url) and
            isinstance(self.embedding, list) and
            len(self.embedding) > 0 and
            isinstance(self.chunk_index, int) and
            isinstance(self.total_chunks, int) and
            self.chunk_index >= 0 and
            self.total_chunks > 0 and
            self.chunk_index < self.total_chunks
        )