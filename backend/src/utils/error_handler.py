"""
Utility module for error handling and exception management.
"""
import logging
from typing import Callable, Any, Type, Union
from functools import wraps
import sys
import traceback


class ErrorHandler:
    """
    Utility class for error handling and exception management.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def log_error(self, error: Exception, context: str = "", level: int = logging.ERROR):
        """
        Log an error with context information.

        Args:
            error: Exception to log
            context: Context information about where the error occurred
            level: Logging level (default: ERROR)
        """
        error_msg = f"Error in {context}: {str(error)}"
        self.logger.log(level, error_msg)
        self.logger.log(level, f"Traceback: {traceback.format_exc()}")

    def handle_error(self, error: Exception, context: str = "", default_return: Any = None):
        """
        Handle an error by logging it and optionally returning a default value.

        Args:
            error: Exception to handle
            context: Context information about where the error occurred
            default_return: Default value to return if error occurs

        Returns:
            Default value or raises the exception if no default provided
        """
        self.log_error(error, context)
        if default_return is not None:
            return default_return
        raise error

    def safe_execute(self, func: Callable, *args, context: str = "", default_return: Any = None, **kwargs):
        """
        Safely execute a function, catching and handling any exceptions.

        Args:
            func: Function to execute
            *args: Arguments to pass to the function
            context: Context information about where the function is being executed
            default_return: Default value to return if an exception occurs
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Result of the function or default value if an exception occurs
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            return self.handle_error(e, context, default_return)


def error_handler(func: Callable) -> Callable:
    """
    Decorator to handle errors in functions.

    Args:
        func: Function to wrap with error handling

    Returns:
        Wrapped function with error handling
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        error_handler_util = ErrorHandler()
        context = f"{func.__module__}.{func.__name__}"
        try:
            return func(*args, **kwargs)
        except Exception as e:
            return error_handler_util.handle_error(e, context)
    return wrapper


def retry_on_failure(max_retries: int = 3, exceptions: Union[Type[Exception], tuple] = Exception):
    """
    Decorator to retry a function if it fails with specific exceptions.

    Args:
        max_retries: Maximum number of retry attempts
        exceptions: Exception types to retry on

    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logging.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {str(e)}. Retrying...")
                    else:
                        logging.error(f"All {max_retries} attempts failed for {func.__name__}: {str(e)}")
            raise last_exception
        return wrapper
    return decorator


class CustomException(Exception):
    """
    Base class for custom exceptions in the application.
    """
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}

    def __str__(self):
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class ConfigurationError(CustomException):
    """
    Exception raised when there's an issue with configuration.
    """
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "CONFIG_ERROR", details)


class ProcessingError(CustomException):
    """
    Exception raised when there's an issue during document processing.
    """
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "PROCESSING_ERROR", details)


class StorageError(CustomException):
    """
    Exception raised when there's an issue with storage operations.
    """
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "STORAGE_ERROR", details)


class EmbeddingError(CustomException):
    """
    Exception raised when there's an issue with embedding generation.
    """
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "EMBEDDING_ERROR", details)


class NetworkError(CustomException):
    """
    Exception raised when there's a network-related issue.
    """
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "NETWORK_ERROR", details)