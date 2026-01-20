"""Persistent rate limiting utilities for AI endpoints.

Implements database-backed rate limiting to prevent abuse.
"""

from datetime import datetime, timedelta, timezone

from app.extensions import db
from app.models import RateLimit
from app.ai.exceptions import RateLimitExceededError


class AIRateLimiter:
    """Persistent rate limiter for AI API endpoints."""

    def __init__(self, max_requests=10, window_duration=3600):
        """Initialize rate limiter.

        Args:
            max_requests: Maximum requests allowed in window
            window_duration: Window duration in seconds (default: 1 hour)
        """
        self.max_requests = max_requests
        self.window_duration = window_duration

    def check_rate_limit(self, user_id, endpoint):
        """Check if user has exceeded rate limit for endpoint.

        Args:
            user_id: User ID
            endpoint: API endpoint identifier

        Raises:
            RateLimitExceededError: If rate limit is exceeded

        Returns:
            bool: True if within limit
        """
        # Get or create rate limit record
        rate_limit = RateLimit.query.filter_by(
            user_id=user_id, endpoint=endpoint
        ).first()

        if not rate_limit:
            # First request - create new record
            rate_limit = RateLimit(
                user_id=user_id,
                endpoint=endpoint,
                request_count=0,
                window_start=datetime.now(timezone.utc).replace(tzinfo=None),
                window_duration=self.window_duration,
            )
            db.session.add(rate_limit)
            db.session.commit()

        # Check if window has expired
        window_end = rate_limit.window_start + timedelta(
            seconds=rate_limit.window_duration
        )
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if now > window_end:
            # Window expired - reset counter
            rate_limit.request_count = 0
            rate_limit.window_start = now
            db.session.commit()

        # Check if limit exceeded
        if rate_limit.request_count >= self.max_requests:
            time_remaining = window_end - now
            minutes_remaining = int(time_remaining.total_seconds() / 60)
            raise RateLimitExceededError(
                f"Rate limit exceeded. Try again in {minutes_remaining} minutes."
            )

        return True

    def increment_count(self, user_id, endpoint):
        """Increment request count for user and endpoint.

        Args:
            user_id: User ID
            endpoint: API endpoint identifier
        """
        rate_limit = RateLimit.query.filter_by(
            user_id=user_id, endpoint=endpoint
        ).first()

        if rate_limit:
            rate_limit.request_count += 1
            db.session.commit()

    def get_remaining_requests(self, user_id, endpoint):
        """Get remaining requests for user and endpoint.

        Args:
            user_id: User ID
            endpoint: API endpoint identifier

        Returns:
            int: Number of remaining requests
        """
        rate_limit = RateLimit.query.filter_by(
            user_id=user_id, endpoint=endpoint
        ).first()

        if not rate_limit:
            return self.max_requests

        # Check if window has expired
        window_end = rate_limit.window_start + timedelta(
            seconds=rate_limit.window_duration
        )
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if now > window_end:
            return self.max_requests

        return max(0, self.max_requests - rate_limit.request_count)
