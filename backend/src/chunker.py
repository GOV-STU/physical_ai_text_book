"""
Module for segmenting text into appropriate chunks for embedding.
"""
import re
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata."""
    id: str
    content: str
    source_url: str
    chunk_index: int
    total_chunks: int
    metadata: Dict[str, Any]
    created_at: float


class Chunker:
    """
    Segments text into appropriate chunks for embedding with overlap preservation.
    """

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text: str, source_url: str = "", metadata: Dict[str, Any] = None) -> List[TextChunk]:
        """
        Split text into chunks of specified size with overlap.

        Args:
            text: Text to chunk
            source_url: URL where text originated
            metadata: Additional metadata to include with each chunk

        Returns:
            List of TextChunk objects
        """
        if not text:
            return []

        if metadata is None:
            metadata = {}

        # Split text into sentences to maintain semantic boundaries
        sentences = self._split_into_sentences(text)

        # Create chunks using a sliding window approach
        chunks = []
        current_chunk = ""
        chunk_index = 0

        i = 0
        while i < len(sentences):
            sentence = sentences[i]

            # If adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # Save current chunk
                chunk = TextChunk(
                    id=f"{hash(source_url) % 1000000}_{chunk_index}",  # More memory efficient ID
                    content=current_chunk.strip(),
                    source_url=source_url,
                    chunk_index=chunk_index,
                    total_chunks=0,  # Will be updated later
                    metadata=metadata.copy(),
                    created_at=0  # Will be updated later
                )
                chunks.append(chunk)

                # Memory management: Clear the current chunk string to free memory
                current_chunk = ""

                # Move to next chunk with overlap
                chunk_index += 1

                # Start new chunk with overlap - only keep the overlap portion
                if i > 0:  # Only apply overlap if not at the beginning
                    # Find sentences that contribute to the overlap
                    prev_sentence = sentences[i-1] if i > 0 else ""
                    # Use a simple approach: take last part of previous sentence for overlap
                    overlap_text = prev_sentence[-self.chunk_overlap:] if len(prev_sentence) > self.chunk_overlap else prev_sentence
                    current_chunk = overlap_text

                # Add the current sentence if it fits, otherwise start fresh
                if len(sentence) <= self.chunk_size:
                    current_chunk += " " + sentence
                    i += 1
                else:
                    # Sentence is too long, need to split it
                    sub_chunks = self._split_long_sentence(sentence)
                    for sub_chunk in sub_chunks:
                        if len(current_chunk) + len(sub_chunk) <= self.chunk_size:
                            current_chunk += " " + sub_chunk
                        else:
                            if current_chunk.strip():
                                chunk = TextChunk(
                                    id=f"{hash(source_url) % 1000000}_{chunk_index}",
                                    content=current_chunk.strip(),
                                    source_url=source_url,
                                    chunk_index=chunk_index,
                                    total_chunks=0,  # Will be updated later
                                    metadata=metadata.copy(),
                                    created_at=0  # Will be updated later
                                )
                                chunks.append(chunk)
                                chunk_index += 1
                                current_chunk = sub_chunk
                            else:
                                current_chunk = sub_chunk
                    i += 1
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                i += 1

        # Add the last chunk if it has content
        if current_chunk.strip():
            chunk = TextChunk(
                id=f"{hash(source_url) % 1000000}_{chunk_index}",
                content=current_chunk.strip(),
                source_url=source_url,
                chunk_index=chunk_index,
                total_chunks=0,  # Will be updated later
                metadata=metadata.copy(),
                created_at=0  # Will be updated later
            )
            chunks.append(chunk)

        # Update total_chunks for all chunks
        total_chunks = len(chunks)
        for i, chunk in enumerate(chunks):
            chunks[i].total_chunks = total_chunks
            chunks[i].created_at = __import__('time').time()

        return chunks

    def chunk_large_text_streaming(self, text: str, source_url: str = "", metadata: Dict[str, Any] = None,
                                  chunk_callback=None) -> List[TextChunk]:
        """
        Memory-efficient chunking for very large texts using streaming approach.
        Calls chunk_callback for each chunk to process it without storing all in memory.

        Args:
            text: Text to chunk
            source_url: URL where text originated
            metadata: Additional metadata to include with each chunk
            chunk_callback: Optional callback function to process each chunk as it's created

        Returns:
            List of TextChunk objects (empty if callback is provided)
        """
        if not text:
            return []

        if metadata is None:
            metadata = {}

        # Split text into sentences to maintain semantic boundaries
        sentences = self._split_into_sentences(text)

        chunks = []
        current_chunk = ""
        chunk_index = 0

        i = 0
        while i < len(sentences):
            sentence = sentences[i]

            # If adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # Process current chunk
                chunk = TextChunk(
                    id=f"{hash(source_url) % 1000000}_{chunk_index}",
                    content=current_chunk.strip(),
                    source_url=source_url,
                    chunk_index=chunk_index,
                    total_chunks=0,  # Will be updated later
                    metadata=metadata.copy(),
                    created_at=0
                )

                if chunk_callback:
                    # Call the callback to process the chunk (e.g., embed and store immediately)
                    chunk_callback(chunk)
                    # Don't store in memory if using callback
                else:
                    chunks.append(chunk)

                # Memory management: Clear the current chunk string to free memory
                current_chunk = ""

                # Move to next chunk with overlap
                chunk_index += 1

                # Start new chunk with overlap - only keep the overlap portion
                if i > 0:  # Only apply overlap if not at the beginning
                    prev_sentence = sentences[i-1] if i > 0 else ""
                    overlap_text = prev_sentence[-self.chunk_overlap:] if len(prev_sentence) > self.chunk_overlap else prev_sentence
                    current_chunk = overlap_text

                # Add the current sentence if it fits, otherwise start fresh
                if len(sentence) <= self.chunk_size:
                    current_chunk += " " + sentence
                    i += 1
                else:
                    # Sentence is too long, need to split it
                    sub_chunks = self._split_long_sentence(sentence)
                    for sub_chunk in sub_chunks:
                        if len(current_chunk) + len(sub_chunk) <= self.chunk_size:
                            current_chunk += " " + sub_chunk
                        else:
                            if current_chunk.strip():
                                chunk = TextChunk(
                                    id=f"{hash(source_url) % 1000000}_{chunk_index}",
                                    content=current_chunk.strip(),
                                    source_url=source_url,
                                    chunk_index=chunk_index,
                                    total_chunks=0,
                                    metadata=metadata.copy(),
                                    created_at=0
                                )
                                if chunk_callback:
                                    chunk_callback(chunk)
                                else:
                                    chunks.append(chunk)
                                chunk_index += 1
                                current_chunk = sub_chunk
                            else:
                                current_chunk = sub_chunk
                    i += 1
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                i += 1

        # Process the last chunk if it has content
        if current_chunk.strip():
            chunk = TextChunk(
                id=f"{hash(source_url) % 1000000}_{chunk_index}",
                content=current_chunk.strip(),
                source_url=source_url,
                chunk_index=chunk_index,
                total_chunks=0,
                metadata=metadata.copy(),
                created_at=0
            )
            if chunk_callback:
                chunk_callback(chunk)
            else:
                chunks.append(chunk)

        # Update total_chunks for all chunks if not using callback
        if not chunk_callback:
            total_chunks = len(chunks)
            for i, chunk in enumerate(chunks):
                chunks[i].total_chunks = total_chunks
                chunks[i].created_at = __import__('time').time()

        return chunks if not chunk_callback else []

    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences while preserving abbreviations and other edge cases.

        Args:
            text: Text to split into sentences

        Returns:
            List of sentences
        """
        # Handle common abbreviations to avoid splitting on them
        abbreviations = [
            'Dr.', 'Mr.', 'Mrs.', 'Ms.', 'Prof.', 'Sr.', 'Jr.',
            'vs.', 'etc.', 'i.e.', 'e.g.', 'U.S.', 'U.K.', 'U.N.',
            'Jan.', 'Feb.', 'Mar.', 'Apr.', 'Jun.', 'Jul.', 'Aug.',
            'Sep.', 'Oct.', 'Nov.', 'Dec.', 'Ph.D.', 'M.D.', 'B.A.', 'M.A.'
        ]

        # Temporarily replace abbreviations to avoid sentence splitting
        temp_text = text
        abbreviation_map = {}
        for i, abbr in enumerate(abbreviations):
            temp_key = f"__ABBR_{i}__"
            temp_text = temp_text.replace(abbr, temp_key)
            abbreviation_map[temp_key] = abbr

        # Split on sentence boundaries (., !, ?) followed by whitespace and capital letter
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', temp_text)

        # Restore abbreviations
        final_sentences = []
        for sentence in sentences:
            for temp_key, abbr in abbreviation_map.items():
                sentence = sentence.replace(temp_key, abbr)
            final_sentences.append(sentence.strip())

        # Filter out empty sentences
        return [s for s in final_sentences if s.strip()]

    def _split_long_sentence(self, sentence: str) -> List[str]:
        """
        Split a very long sentence into smaller chunks.

        Args:
            sentence: Long sentence to split

        Returns:
            List of smaller text chunks
        """
        if len(sentence) <= self.chunk_size:
            return [sentence]

        # Split by words to maintain word boundaries
        words = sentence.split()
        chunks = []
        current_chunk = ""

        for word in words:
            if len(current_chunk) + len(word) <= self.chunk_size:
                if current_chunk:
                    current_chunk += " " + word
                else:
                    current_chunk = word
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = word
                else:
                    # Word is longer than chunk size, force split
                    if len(word) > self.chunk_size:
                        # Split the long word
                        for i in range(0, len(word), self.chunk_size):
                            chunks.append(word[i:i + self.chunk_size])
                        current_chunk = ""
                    else:
                        current_chunk = word

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def chunk_document(self, content: str, source_url: str = "", metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Process an entire document into chunks with additional metadata.

        Args:
            content: Document content to chunk
            source_url: URL where document originated
            metadata: Additional metadata to include

        Returns:
            List of dictionaries representing chunks with metadata
        """
        if metadata is None:
            metadata = {}

        text_chunks = self.chunk_text(content, source_url, metadata)

        # Convert to dictionaries for easier processing
        result = []
        for chunk in text_chunks:
            result.append({
                'id': chunk.id,
                'content': chunk.content,
                'source_url': chunk.source_url,
                'chunk_index': chunk.chunk_index,
                'total_chunks': chunk.total_chunks,
                'metadata': chunk.metadata,
                'created_at': chunk.created_at
            })

        return result