import time
import asyncio
import logging
import requests
from functools import wraps
from typing import List, Callable
from fastapi import HTTPException
from twilio.base.exceptions import TwilioException
from openai import OpenAIError
from firebase_admin import exceptions as firebase_exceptions

logger = logging.getLogger(__name__)

class DatabaseOperationError(Exception):
    """Raised when a database operation fails"""
    pass

class MessageDeliveryError(Exception):
    """Raised when message delivery fails"""
    pass

def retry_with_backoff(
    retries=3,
    backoff_in_seconds=1,
    exceptions_to_check=None,
):
    """
    Universal retry decorator with exponential backoff.
    Handles both sync and async functions.
    """
    if exceptions_to_check is None:
        exceptions_to_check = (
            TwilioException,
            OpenAIError,
            firebase_exceptions.FirebaseError,
            requests.exceptions.RequestException,
            DatabaseOperationError,
            MessageDeliveryError,
        )

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            delay = backoff_in_seconds
            last_exception = None

            for attempt in range(retries + 1):
                try:
                    # Call the function and handle both sync/async cases
                    result = func(*args, **kwargs)
                    if asyncio.iscoroutine(result):
                        return await result
                    return result
                    
                except exceptions_to_check as e:
                    last_exception = e
                    if attempt == retries:
                        logger.error(f"Final retry failed for {func.__name__}: {str(e)}")
                        raise
                    logger.warning(
                        f"Retry {attempt + 1}/{retries} for {func.__name__} "
                        f"after {delay} seconds. Error: {str(e)}"
                    )
                    await asyncio.sleep(delay)
                    delay *= 2

            raise last_exception
        return wrapper
    return decorator

def handle_api_error(error: Exception) -> str:
    """
    Handle API errors and return user-friendly messages
    """
    error_msg = str(error)
    logger.error(f"API Error: {error_msg}")
    
    if isinstance(error, DatabaseOperationError):
        return "Database operation failed. Please try again later."
    elif isinstance(error, MessageDeliveryError):
        return "Failed to deliver message. Please try again."
    else:
        return "An unexpected error occurred. Please try again later."