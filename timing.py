import logging
import time

logger = logging.getLogger(__name__)


def timer(func):
    """Log how long the decorated function takes to run."""

    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        logger.info("%s took %.3f s", func.__name__, end - start)
        return result

    return wrapper
