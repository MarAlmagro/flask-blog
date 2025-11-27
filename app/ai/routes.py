"""AI routes module.

Provides JSON API endpoints for AI-powered post transformations.
Implements session-based rate limiting.
"""

import os

from flask import jsonify, request, session
from flask_login import current_user, login_required
import google.generativeai as genai
from google.api_core import exceptions as google_api_exceptions
from openai import APIConnectionError, APIError, OpenAI, RateLimitError

from app.ai import ai_bp
from app.extensions import db
from app.models import Post, SocialPost

# Rate limiting configuration
MAX_REQUESTS_PER_SESSION = 10
RATE_LIMIT_KEY = "ai_request_count"
RATE_LIMIT_MESSAGE = "Rate limit exceeded"
POST_ID_REQUIRED_MESSAGE = "post_id required"
POST_NOT_FOUND_MESSAGE = "Post not found"
ACCESS_DENIED_MESSAGE = "Access denied"


def check_rate_limit():
    """Check if user has exceeded rate limit.

    Returns:
        bool: True if within limit, False if exceeded
    """
    count = session.get(RATE_LIMIT_KEY, 0)
    return count < MAX_REQUESTS_PER_SESSION


def increment_rate_limit():
    """Increment rate limit counter for current session."""
    session[RATE_LIMIT_KEY] = session.get(RATE_LIMIT_KEY, 0) + 1


def build_summary_prompt(post):
    """Build prompt for post summary generation.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return f"""Summarize the following blog post in 2-3 sentences:

Title: {post.title}

Content:
{post.body_markdown}

Summary:"""


def build_tags_prompt(post):
    """Build prompt for tag suggestions.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return (
        "Suggest 3-5 relevant tags for this blog post. "
        "Return only comma-separated tag names, no explanations:\n\n"
        f"Title: {post.title}\n\n"
        "Content:\n"
        f"{post.body_markdown}\n\n"
        "Tags:"
    )


def build_linkedin_prompt(post):
    """Build prompt for LinkedIn-style conversion.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return (
        "Convert this blog post into a professional LinkedIn post format. "
        "Make it engaging and suitable for LinkedIn's audience:\n\n"
        f"Title: {post.title}\n\n"
        "Content:\n"
        f"{post.body_markdown}\n\n"
        "LinkedIn Post:"
    )


def build_twitter_prompt(post):
    """Build prompt for Twitter thread conversion.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return (
        "Convert this blog post into a Twitter thread. Break it into multiple "
        "tweets, each under 280 characters. Number each tweet:\n\n"
        f"Title: {post.title}\n\n"
        "Content:\n"
        f"{post.body_markdown}\n\n"
        "Twitter Thread:"
    )


def call_openai(prompt):
    """Call OpenAI API with given prompt.

    Args:
        prompt: Prompt text

    Returns:
        str: Generated text or None if error
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None

    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7,
        )
    except (APIError, APIConnectionError, RateLimitError, TimeoutError):
        return None

    if not response.choices:
        return None

    first_choice = response.choices[0]
    message = getattr(first_choice, "message", None)
    content = getattr(message, "content", None)
    if not content:
        return None
    return content.strip()


def call_gemini(prompt):
    """Call Google Gemini API with given prompt.

    Args:
        prompt: Prompt text

    Returns:
        str: Generated text or None if error
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None

    genai.configure(api_key=api_key)
    try:
        model = genai.GenerativeModel("gemini-pro")
        response = model.generate_content(prompt)
    except (google_api_exceptions.GoogleAPIError, ValueError):
        return None

    text = getattr(response, "text", None)
    if not text:
        return None
    return text.strip()


def call_ai_provider(prompt):
    """Call available AI provider (OpenAI or Gemini).

    Args:
        prompt: Prompt text

    Returns:
        str: Generated text or error message
    """
    # Try OpenAI first, then Gemini
    result = call_openai(prompt)
    if result:
        return result

    result = call_gemini(prompt)
    if result:
        return result

    return "AI service unavailable. Please check API keys."


@ai_bp.route("/summary", methods=["POST"])
@login_required
def summary():
    """Generate summary for a post.

    Request body must contain 'post_id'.
    Uses cached summary if available.

    Returns:
        JSON: Summary text or error message
    """
    if not check_rate_limit():
        return jsonify({"error": RATE_LIMIT_MESSAGE}), 429

    post_id = request.json.get("post_id")
    if not post_id:
        return jsonify({"error": POST_ID_REQUIRED_MESSAGE}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": POST_NOT_FOUND_MESSAGE}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({"error": ACCESS_DENIED_MESSAGE}), 403

    # Check cache first
    if post.summary_cached:
        return jsonify({"summary": post.summary_cached, "cached": True})

    # Generate new summary
    prompt = build_summary_prompt(post)
    result = call_ai_provider(prompt)

    # Cache the result
    post.summary_cached = result
    db.session.commit()

    increment_rate_limit()

    return jsonify({"summary": result, "cached": False})


@ai_bp.route("/tags", methods=["POST"])
@login_required
def tags():
    """Generate tag suggestions for a post.

    Request body must contain 'post_id'.
    Uses cached tags if available.

    Returns:
        JSON: Comma-separated tags or error message
    """
    if not check_rate_limit():
        return jsonify({"error": RATE_LIMIT_MESSAGE}), 429

    post_id = request.json.get("post_id")
    if not post_id:
        return jsonify({"error": POST_ID_REQUIRED_MESSAGE}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": POST_NOT_FOUND_MESSAGE}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({"error": ACCESS_DENIED_MESSAGE}), 403

    # Check cache first
    if post.ai_tags_cached:
        return jsonify({"tags": post.ai_tags_cached, "cached": True})

    # Generate new tags
    prompt = build_tags_prompt(post)
    result = call_ai_provider(prompt)

    # Cache the result
    post.ai_tags_cached = result
    db.session.commit()

    increment_rate_limit()

    return jsonify({"tags": result, "cached": False})


@ai_bp.route("/linkedin", methods=["POST"])
@login_required
def linkedin():
    """Convert post to LinkedIn format.

    Request body must contain 'post_id'.
    Optionally saves the result as a SocialPost.

    Returns:
        JSON: LinkedIn-formatted text or error message
    """
    if not check_rate_limit():
        return jsonify({"error": RATE_LIMIT_MESSAGE}), 429

    post_id = request.json.get("post_id")
    if not post_id:
        return jsonify({"error": POST_ID_REQUIRED_MESSAGE}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": POST_NOT_FOUND_MESSAGE}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({"error": ACCESS_DENIED_MESSAGE}), 403

    prompt = build_linkedin_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    # Save as SocialPost
    social_post = SocialPost.query.filter_by(
        post_id=post_id, platform="linkedin"
    ).first()
    if social_post:
        social_post.content = result
    else:
        social_post = SocialPost(post_id=post_id, platform="linkedin", content=result)
        db.session.add(social_post)
    db.session.commit()

    return jsonify({"linkedin": result})


@ai_bp.route("/twitter", methods=["POST"])
@login_required
def twitter():
    """Convert post to Twitter thread format.

    Request body must contain 'post_id'.
    Optionally saves the result as a SocialPost.

    Returns:
        JSON: Twitter thread text or error message
    """
    if not check_rate_limit():
        return jsonify({"error": RATE_LIMIT_MESSAGE}), 429

    post_id = request.json.get("post_id")
    if not post_id:
        return jsonify({"error": POST_ID_REQUIRED_MESSAGE}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": POST_NOT_FOUND_MESSAGE}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({"error": ACCESS_DENIED_MESSAGE}), 403

    prompt = build_twitter_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    # Save as SocialPost
    social_post = SocialPost.query.filter_by(
        post_id=post_id, platform="twitter"
    ).first()
    if social_post:
        social_post.content = result
    else:
        social_post = SocialPost(post_id=post_id, platform="twitter", content=result)
        db.session.add(social_post)
    db.session.commit()

    return jsonify({"twitter": result})
