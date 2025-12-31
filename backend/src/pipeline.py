"""
Main pipeline orchestrator for the URL ingestion and embedding process.
"""
from typing import List, Dict, Any
import logging
from datetime import datetime
import time

from .url_fetcher import URLFetcher
from .text_cleaner import TextCleaner
from .chunker import Chunker
from .embedder import Embedder
from .storage import Storage
from .config import ConfigManager
from .models.processing_job import ProcessingJob
from .utils.error_handler import ErrorHandler
from .utils.logger import get_logger, log_execution_time


class PipelineOrchestrator:
    """
    Coordinates all modules in the ingestion pipeline sequence.
    """

    def __init__(self, config_manager: ConfigManager):
        """
        Initialize the pipeline orchestrator with configuration.

        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self.error_handler = ErrorHandler()

        # Initialize components based on configuration
        cohere_config = self.config.get_cohere_config()
        qdrant_config = self.config.get_qdrant_config()
        processing_config = self.config.get_processing_config()

        self.url_fetcher = URLFetcher(
            timeout=processing_config.get('request_timeout', 30),
            max_retries=processing_config.get('max_retries', 3),
            rate_limit_delay=processing_config.get('rate_limit_delay', 1.0)
        )
        self.text_cleaner = TextCleaner()
        self.chunker = Chunker(
            chunk_size=processing_config.get('chunk_size', 512),
            chunk_overlap=processing_config.get('chunk_overlap', 50)
        )
        self.embedder = Embedder(
            api_key=cohere_config.get('api_key'),
            model=cohere_config.get('model', 'embed-multilingual-v2.0'),
            max_retries=processing_config.get('max_retries', 3),
            batch_size=processing_config.get('batch_size', 10)
        )
        self.storage = Storage(
            url=qdrant_config.get('url'),
            api_key=qdrant_config.get('api_key'),
            collection_name=qdrant_config.get('collection_name', 'document_embeddings')
        )

    @log_execution_time
    def process_single_url(self, url: str) -> List[Dict[str, Any]]:
        """
        Process a single URL through the entire pipeline.

        Args:
            url: URL to process

        Returns:
            List of processed document chunks
        """
        self.logger.info(f"Processing URL: {url}")

        try:
            # Step 1: Fetch URL content
            start_time = time.time()
            fetch_result = self.url_fetcher.fetch_url(url)
            fetch_time = time.time() - start_time

            if not fetch_result:
                self.logger.error(f"Failed to fetch URL: {url}")
                return []

            self.logger.info(f"Fetched content from {url} in {fetch_time:.2f}s, title: {fetch_result.get('title', 'Unknown')}")

            # Step 2: Clean and extract content
            start_time = time.time()
            processed_doc = self.text_cleaner.process_document(fetch_result['content'])
            clean_time = time.time() - start_time
            self.logger.info(f"Extracted content with {processed_doc['word_count']} words from {url} in {clean_time:.2f}s")

            # Step 3: Chunk the content
            start_time = time.time()
            metadata = {
                'title': fetch_result.get('title', ''),
                'headings': fetch_result.get('metadata', {}).get('headings', []),
                'word_count': processed_doc['word_count']
            }
            chunks = self.chunker.chunk_document(
                processed_doc['content'],
                source_url=url,
                metadata=metadata
            )
            chunk_time = time.time() - start_time
            self.logger.info(f"Created {len(chunks)} chunks from {url} in {chunk_time:.2f}s")

            # Step 4: Generate embeddings
            start_time = time.time()
            chunks_with_embeddings = self.embedder.embed_chunks(chunks)
            embed_time = time.time() - start_time
            self.logger.info(f"Generated embeddings for {len(chunks_with_embeddings)} chunks from {url} in {embed_time:.2f}s")

            # Step 5: Store in vector database
            start_time = time.time()
            success = self.storage.store_embeddings(chunks_with_embeddings)
            store_time = time.time() - start_time
            if success:
                self.logger.info(f"Successfully stored {len(chunks_with_embeddings)} embeddings for {url} in {store_time:.2f}s")
            else:
                self.logger.error(f"Failed to store embeddings for {url}")

            return chunks_with_embeddings

        except Exception as e:
            self.error_handler.log_error(e, f"process_single_url for {url}")
            return []

    def process_urls(self, urls: List[str]) -> ProcessingJob:
        """
        Process multiple URLs through the pipeline and return a job summary.

        Args:
            urls: List of URLs to process

        Returns:
            ProcessingJob instance with results
        """
        job_id = f"job_{int(time.time())}_{len(urls)}"
        job = ProcessingJob(
            job_id=job_id,
            urls=urls,
            status='pending',
            progress={'processed': 0, 'failed': 0, 'total': len(urls)},
            started_at=datetime.utcnow(),
            config=self.config.get_all()
        )

        self.logger.info(f"Starting job {job_id} for {len(urls)} URLs")

        # Start the job
        job.start_job()

        try:
            total_processed = 0
            total_failed = 0

            for i, url in enumerate(urls):
                self.logger.info(f"Processing URL {i+1}/{len(urls)}: {url}")

                try:
                    chunks = self.process_single_url(url)
                    if chunks:
                        total_processed += 1
                        self.logger.info(f"Successfully processed {url} into {len(chunks)} chunks")
                    else:
                        total_failed += 1
                        job.add_error(url, "No content retrieved or processing failed")
                        self.logger.error(f"Failed to process {url}")

                    # Update progress
                    job.update_progress(processed=total_processed, failed=total_failed)

                except Exception as e:
                    total_failed += 1
                    job.add_error(url, str(e))
                    self.logger.error(f"Error processing {url}: {str(e)}")
                    job.update_progress(processed=total_processed, failed=total_failed)

            # Complete the job
            if total_failed == 0:
                job.complete_job()
                self.logger.info(f"Job {job_id} completed successfully")
            else:
                job.status = 'completed_with_errors'  # Custom status for partial success
                job.completed_at = datetime.utcnow()
                self.logger.info(f"Job {job_id} completed with {total_failed} failures")

        except Exception as e:
            job.status = 'failed'
            job.completed_at = datetime.utcnow()
            job.add_error('pipeline', str(e))
            self.logger.error(f"Job {job_id} failed: {str(e)}")

        return job

    @log_execution_time
    def run_pipeline(self, urls: List[str]) -> Dict[str, Any]:
        """
        Run the complete ingestion pipeline for a list of URLs.

        Args:
            urls: List of URLs to process

        Returns:
            Dictionary with job results and statistics
        """
        self.logger.info(f"Starting pipeline for {len(urls)} URLs")

        # Process the URLs
        job = self.process_urls(urls)

        # Prepare results
        results = {
            'job_id': job.job_id,
            'status': job.status,
            'urls_processed': job.progress['processed'],
            'urls_failed': job.progress['failed'],
            'total_urls': job.progress['total'],
            'started_at': job.started_at.isoformat(),
            'completed_at': job.completed_at.isoformat() if job.completed_at else None,
            'completion_percentage': job.get_completion_percentage(),
            'error_log': job.error_log,
            'success_rate': (job.progress['processed'] / job.progress['total']) * 100 if job.progress['total'] > 0 else 0
        }

        self.logger.info(f"Pipeline completed. Success rate: {results['success_rate']:.2f}%")

        return results