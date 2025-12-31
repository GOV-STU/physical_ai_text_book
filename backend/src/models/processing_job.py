"""
Data model for representing an ingestion job that processes multiple URLs.
"""
from dataclasses import dataclass
from typing import Dict, Any, List
from datetime import datetime


@dataclass
class ProcessingJob:
    """
    Represents an ingestion job that processes multiple URLs and tracks the progress of the embedding pipeline.
    """
    job_id: str
    urls: List[str]
    status: str  # pending, processing, completed, failed
    progress: Dict[str, int]  # processed, failed, total
    started_at: datetime
    completed_at: datetime = None
    error_log: List[Dict[str, Any]] = None
    config: Dict[str, Any] = None

    def __post_init__(self):
        """
        Initialize default values after dataclass creation.
        """
        if self.error_log is None:
            self.error_log = []
        if self.config is None:
            self.config = {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the ProcessingJob to a dictionary.

        Returns:
            Dictionary representation of the ProcessingJob
        """
        return {
            'job_id': self.job_id,
            'urls': self.urls,
            'status': self.status,
            'progress': self.progress,
            'started_at': self.started_at.isoformat() if isinstance(self.started_at, datetime) else self.started_at,
            'completed_at': self.completed_at.isoformat() if self.completed_at and isinstance(self.completed_at, datetime) else None,
            'error_log': self.error_log,
            'config': self.config
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProcessingJob':
        """
        Create a ProcessingJob from a dictionary.

        Args:
            data: Dictionary with ProcessingJob data

        Returns:
            ProcessingJob instance
        """
        # Handle datetime conversion
        started_at = data.get('started_at', datetime.utcnow())
        if isinstance(started_at, str):
            try:
                started_at = datetime.fromisoformat(started_at.replace('Z', '+00:00'))
            except ValueError:
                started_at = datetime.utcnow()

        completed_at = data.get('completed_at')
        if completed_at and isinstance(completed_at, str):
            try:
                completed_at = datetime.fromisoformat(completed_at.replace('Z', '+00:00'))
            except ValueError:
                completed_at = None

        return cls(
            job_id=data.get('job_id', ''),
            urls=data.get('urls', []),
            status=data.get('status', 'pending'),
            progress=data.get('progress', {'processed': 0, 'failed': 0, 'total': 0}),
            started_at=started_at,
            completed_at=completed_at,
            error_log=data.get('error_log', []),
            config=data.get('config', {})
        )

    def add_error(self, url: str, error: str):
        """
        Add an error to the error log.

        Args:
            url: URL that failed
            error: Error message
        """
        self.error_log.append({
            'url': url,
            'error': error,
            'timestamp': datetime.utcnow().isoformat()
        })

    def update_progress(self, processed: int = None, failed: int = None):
        """
        Update the progress of the job.

        Args:
            processed: Number of URLs processed (optional)
            failed: Number of URLs that failed (optional)
        """
        if processed is not None:
            self.progress['processed'] = processed
        if failed is not None:
            self.progress['failed'] = failed

    def get_completion_percentage(self) -> float:
        """
        Get the completion percentage of the job.

        Returns:
            Completion percentage as a float
        """
        total = self.progress.get('total', 0)
        if total == 0:
            return 0.0

        processed = self.progress.get('processed', 0)
        return (processed / total) * 100

    def is_complete(self) -> bool:
        """
        Check if the job is complete.

        Returns:
            True if the job is complete, False otherwise
        """
        return self.status in ['completed', 'failed']

    def is_successful(self) -> bool:
        """
        Check if the job completed successfully.

        Returns:
            True if the job completed successfully, False otherwise
        """
        return self.status == 'completed'

    def is_failed(self) -> bool:
        """
        Check if the job failed.

        Returns:
            True if the job failed, False otherwise
        """
        return self.status == 'failed'

    def can_start(self) -> bool:
        """
        Check if the job can be started.

        Returns:
            True if the job can be started, False otherwise
        """
        return self.status == 'pending' and len(self.urls) > 0

    def can_process(self) -> bool:
        """
        Check if the job can continue processing.

        Returns:
            True if the job can continue processing, False otherwise
        """
        return self.status == 'processing' and not self.is_complete()

    def start_job(self):
        """
        Start the job.
        """
        if self.can_start():
            self.status = 'processing'
            self.started_at = datetime.utcnow()

    def complete_job(self):
        """
        Mark the job as completed.
        """
        self.status = 'completed'
        self.completed_at = datetime.utcnow()

    def fail_job(self):
        """
        Mark the job as failed.
        """
        self.status = 'failed'
        self.completed_at = datetime.utcnow()