"""AI routes module.

Provides JSON API endpoints for AI-powered post transformations.
Implements session-based rate limiting.
"""

import os
from flask import jsonify, request, session
from flask_login import current_user, login_required

from app.ai import ai_bp
from app.models import Post

# Rate limiting configuration
MAX_REQUESTS_PER_SESSION = 10
RATE_LIMIT_KEY = 'ai_request_count'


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
    return f"""Suggest 3-5 relevant tags for this blog post. Return only comma-separated tag names, no explanations:

Title: {post.title}

Content:
{post.body_markdown}

Tags:"""


def build_linkedin_prompt(post):
    """Build prompt for LinkedIn-style conversion.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return f"""Convert this blog post into a professional LinkedIn post format. Make it engaging and suitable for LinkedIn's audience:

Title: {post.title}

Content:
{post.body_markdown}

LinkedIn Post:"""


def build_twitter_prompt(post):
    """Build prompt for Twitter thread conversion.

    Args:
        post: Post object

    Returns:
        str: Prompt text
    """
    return f"""Convert this blog post into a Twitter thread. Break it into multiple tweets, each under 280 characters. Number each tweet:

Title: {post.title}

Content:
{post.body_markdown}

Twitter Thread:"""


def call_openai(prompt):
    """Call OpenAI API with given prompt.

    Args:
        prompt: Prompt text

    Returns:
        str: Generated text or None if error
    """
    try:
        from openai import OpenAI

        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            return None

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model='gpt-3.5-turbo',
            messages=[
                {'role': 'user', 'content': prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None


def call_gemini(prompt):
    """Call Google Gemini API with given prompt.

    Args:
        prompt: Prompt text

    Returns:
        str: Generated text or None if error
    """
    try:
        import google.generativeai as genai

        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            return None

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return None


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

    return 'AI service unavailable. Please check API keys.'


@ai_bp.route('/summary', methods=['POST'])
@login_required
def summary():
    """Generate summary for a post.

    Request body must contain 'post_id'.

    Returns:
        JSON: Summary text or error message
    """
    if not check_rate_limit():
        return jsonify({'error': 'Rate limit exceeded'}), 429

    post_id = request.json.get('post_id')
    if not post_id:
        return jsonify({'error': 'post_id required'}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    prompt = build_summary_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    return jsonify({'summary': result})


@ai_bp.route('/tags', methods=['POST'])
@login_required
def tags():
    """Generate tag suggestions for a post.

    Request body must contain 'post_id'.

    Returns:
        JSON: Comma-separated tags or error message
    """
    if not check_rate_limit():
        return jsonify({'error': 'Rate limit exceeded'}), 429

    post_id = request.json.get('post_id')
    if not post_id:
        return jsonify({'error': 'post_id required'}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    prompt = build_tags_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    return jsonify({'tags': result})


@ai_bp.route('/linkedin', methods=['POST'])
@login_required
def linkedin():
    """Convert post to LinkedIn format.

    Request body must contain 'post_id'.

    Returns:
        JSON: LinkedIn-formatted text or error message
    """
    if not check_rate_limit():
        return jsonify({'error': 'Rate limit exceeded'}), 429

    post_id = request.json.get('post_id')
    if not post_id:
        return jsonify({'error': 'post_id required'}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    prompt = build_linkedin_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    return jsonify({'linkedin': result})


@ai_bp.route('/twitter', methods=['POST'])
@login_required
def twitter():
    """Convert post to Twitter thread format.

    Request body must contain 'post_id'.

    Returns:
        JSON: Twitter thread text or error message
    """
    if not check_rate_limit():
        return jsonify({'error': 'Rate limit exceeded'}), 429

    post_id = request.json.get('post_id')
    if not post_id:
        return jsonify({'error': 'post_id required'}), 400

    post = Post.query.get(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404

    # Check access
    if post.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    prompt = build_twitter_prompt(post)
    result = call_ai_provider(prompt)

    increment_rate_limit()

    return jsonify({'twitter': result})

