"""
Utility module for logging setup and management.
"""
import logging
import sys
from typing import Optional
from datetime import datetime
import os


class LoggerSetup:
    """
    Utility class for setting up and managing logging configuration.
    """

    def __init__(self, name: str = __name__, level: int = logging.INFO,
                 log_file: Optional[str] = None, format_string: Optional[str] = None):
        """
        Initialize the logger setup.

        Args:
            name: Name of the logger
            level: Logging level (default: INFO)
            log_file: Optional file path to log to
            format_string: Optional format string for log messages
        """
        self.name = name
        self.level = level
        self.log_file = log_file

        if format_string is None:
            self.format_string = (
                "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
            )
        else:
            self.format_string = format_string

        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """
        Set up the logger with the specified configuration.

        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(self.name)
        logger.setLevel(self.level)

        # Prevent adding multiple handlers if logger already exists
        if logger.handlers:
            return logger

        # Create formatter
        formatter = logging.Formatter(self.format_string)

        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Create file handler if log_file is specified
        if self.log_file:
            file_handler = logging.FileHandler(self.log_file)
            file_handler.setLevel(self.level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        return logger

    def get_logger(self) -> logging.Logger:
        """
        Get the configured logger instance.

        Returns:
            Logger instance
        """
        return self.logger

    def set_level(self, level: int):
        """
        Set the logging level.

        Args:
            level: New logging level
        """
        self.logger.setLevel(level)
        for handler in self.logger.handlers:
            handler.setLevel(level)

    def add_file_handler(self, log_file: str, level: int = None):
        """
        Add a file handler to the logger.

        Args:
            log_file: Path to the log file
            level: Logging level for the file handler (uses default if not specified)
        """
        if level is None:
            level = self.level

        formatter = logging.Formatter(self.format_string)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)


def setup_root_logger(level: int = logging.INFO, log_file: Optional[str] = None) -> logging.Logger:
    """
    Set up the root logger for the application.

    Args:
        level: Logging level (default: INFO)
        log_file: Optional file path to log to

    Returns:
        Configured root logger instance
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Clear existing handlers to avoid duplicates
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
    )

    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Create file handler if specified
    if log_file:
        # Create log directory if it doesn't exist
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    return root_logger


def get_logger(name: str = __name__) -> logging.Logger:
    """
    Get a logger instance with the specified name.

    Args:
        name: Name of the logger (default: current module name)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def log_function_call(func):
    """
    Decorator to log function calls with their arguments and results.

    Args:
        func: Function to wrap with logging

    Returns:
        Wrapped function with logging
    """
    import functools

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        logger.debug(f"Calling {func.__name__} with args: {args}, kwargs: {kwargs}")

        try:
            result = func(*args, **kwargs)
            logger.debug(f"{func.__name__} completed successfully")
            return result
        except Exception as e:
            logger.error(f"{func.__name__} failed with error: {str(e)}")
            raise

    return wrapper


class LogContext:
    """
    Context manager for temporarily changing logging level.
    """
    def __init__(self, logger: logging.Logger, level: int):
        self.logger = logger
        self.level = level
        self.original_level = logger.level

    def __enter__(self):
        self.logger.setLevel(self.level)
        return self.logger

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.logger.setLevel(self.original_level)


def log_execution_time(func):
    """
    Decorator to log the execution time of a function.

    Args:
        func: Function to wrap with timing

    Returns:
        Wrapped function with timing
    """
    import functools
    import time

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        start_time = time.time()
        logger.debug(f"Starting execution of {func.__name__}")

        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            execution_time = end_time - start_time
            logger.info(f"{func.__name__} completed in {execution_time:.4f} seconds")
            return result
        except Exception as e:
            end_time = time.time()
            execution_time = end_time - start_time
            logger.error(f"{func.__name__} failed after {execution_time:.4f} seconds: {str(e)}")
            raise

    return wrapper