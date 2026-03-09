"""Custom exceptions for AI services.

Provides specific exception types for different AI service failures.
"""


class AIServiceError(Exception):
    """Base exception for AI service errors."""


class MissingAPIKeyError(AIServiceError):
    """Raised when required API key is not configured."""


class RateLimitExceededError(AIServiceError):
    """Raised when rate limit is exceeded."""


class AIProviderError(AIServiceError):
    """Raised when AI provider returns an error."""
