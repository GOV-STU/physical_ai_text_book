"""
Utility module for retry mechanisms with exponential backoff.
"""
import time
import random
from functools import wraps
from typing import Callable, Any, Type, Union, Tuple
import logging


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    backoff_factor: float = 2.0,
    jitter: bool = True,
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = Exception,
    on_failure: Callable[[Exception, int], None] = None
):
    """
    Decorator to retry a function with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay between retries in seconds
        max_delay: Maximum delay between retries in seconds
        backoff_factor: Factor by which delay increases after each retry
        jitter: Whether to add random jitter to the delay to prevent thundering herd
        exceptions: Exception types to retry on
        on_failure: Optional callback function to call when all retries are exhausted

    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            delay = base_delay

            for attempt in range(max_retries + 1):  # +1 to include the initial attempt
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    current_attempt = attempt + 1

                    if current_attempt > max_retries:
                        # All retries exhausted
                        if on_failure:
                            on_failure(e, current_attempt)
                        raise e

                    # Calculate next delay with exponential backoff
                    next_delay = min(delay * (backoff_factor ** attempt), max_delay)

                    # Add jitter if enabled
                    if jitter:
                        next_delay = next_delay * (0.5 + random.random() * 0.5)

                    logging.warning(
                        f"Attempt {current_attempt}/{max_retries} failed for {func.__name__}: {str(e)}. "
                        f"Retrying in {next_delay:.2f} seconds..."
                    )

                    time.sleep(next_delay)

                    # Update delay for next iteration
                    delay = next_delay

            # This line should never be reached, but included for type safety
            if last_exception:
                raise last_exception

        return wrapper
    return decorator


class RetryHandler:
    """
    Class-based approach for retry mechanisms with more configuration options.
    """

    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        backoff_factor: float = 2.0,
        jitter: bool = True,
        exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = Exception
    ):
        """
        Initialize the retry handler.

        Args:
            max_retries: Maximum number of retry attempts
            base_delay: Initial delay between retries in seconds
            max_delay: Maximum delay between retries in seconds
            backoff_factor: Factor by which delay increases after each retry
            jitter: Whether to add random jitter to the delay
            exceptions: Exception types to retry on
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
        self.jitter = jitter
        self.exceptions = exceptions
        self.logger = logging.getLogger(__name__)

    def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute a function with retry logic.

        Args:
            func: Function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Result of the function execution

        Raises:
            The original exception if all retries are exhausted
        """
        last_exception = None
        delay = self.base_delay

        for attempt in range(self.max_retries + 1):  # +1 to include the initial attempt
            try:
                return func(*args, **kwargs)
            except self.exceptions as e:
                last_exception = e
                current_attempt = attempt + 1

                if current_attempt > self.max_retries:
                    # All retries exhausted
                    self.logger.error(
                        f"All {self.max_retries} retries exhausted for {func.__name__}. Last error: {str(e)}"
                    )
                    raise e

                # Calculate next delay with exponential backoff
                next_delay = min(delay * (self.backoff_factor ** attempt), self.max_delay)

                # Add jitter if enabled
                if self.jitter:
                    next_delay = next_delay * (0.5 + random.random() * 0.5)

                self.logger.warning(
                    f"Attempt {current_attempt}/{self.max_retries} failed for {func.__name__}: {str(e)}. "
                    f"Retrying in {next_delay:.2f} seconds..."
                )

                time.sleep(next_delay)

                # Update delay for next iteration
                delay = next_delay

        # This line should never be reached, but included for type safety
        if last_exception:
            raise last_exception


def retry_on_exception(
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]],
    max_retries: int = 3,
    delay: float = 1.0
):
    """
    Simple retry decorator for specific exceptions with fixed delay.

    Args:
        exceptions: Exception types to retry on
        max_retries: Maximum number of retry attempts
        delay: Fixed delay between retries in seconds

    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries:
                        raise e
                    logging.warning(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {delay}s...")
                    time.sleep(delay)
        return wrapper
    return decorator


# Example usage function
def example_usage():
    """
    Example of how to use the retry mechanisms.
    """
    # Using the decorator
    @retry_with_backoff(max_retries=3, base_delay=1.0, exceptions=(ConnectionError, TimeoutError))
    def unstable_network_call():
        # Simulate a network call that might fail
        import random
        if random.random() < 0.7:  # 70% chance of failure
            raise ConnectionError("Network error occurred")
        return "Success!"

    # Using the RetryHandler class
    retry_handler = RetryHandler(max_retries=3, base_delay=0.5)

    def flaky_function():
        import random
        if random.random() < 0.6:  # 60% chance of failure
            raise ValueError("Flaky operation failed")
        return "Flaky operation succeeded!"

    # Execute with retry
    result = retry_handler.execute_with_retry(flaky_function)
    return result