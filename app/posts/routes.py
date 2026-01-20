"""Posts routes module.

Handles CRUD operations for blog posts and tag management.
"""

import re
import markdown
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Post, Tag
from app.posts import posts_bp


def slugify(text):
    """Convert text to URL-friendly slug.

    Args:
        text: Text to convert

    Returns:
        str: Slug version of text
    """
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text


def generate_unique_slug(base_slug, model_class, exclude_id=None):
    """Generate a unique slug by appending numbers if needed.

    Args:
        base_slug: Base slug to start with
        model_class: Model class (Post or Tag)
        exclude_id: ID to exclude from uniqueness check (for updates)

    Returns:
        str: Unique slug
    """
    slug = base_slug
    counter = 1

    while True:
        query = model_class.query.filter_by(slug=slug)
        if exclude_id:
            query = query.filter(model_class.id != exclude_id)
        if not query.first():
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


def markdown_to_html(markdown_text):
    """Convert Markdown text to HTML.

    Args:
        markdown_text: Markdown formatted text

    Returns:
        str: HTML formatted text
    """
    return markdown.markdown(markdown_text, extensions=["fenced_code", "tables"])


def parse_tags(tag_string):
    """Parse comma-separated tag string into Tag objects.

    Creates tags if they don't exist.

    Args:
        tag_string: Comma-separated tag names

    Returns:
        list: List of Tag objects
    """
    if not tag_string:
        return []

    # Extract and deduplicate tag names (preserve order using dict)
    tag_names = [name.strip() for name in tag_string.split(",") if name.strip()]
    tag_names = list(dict.fromkeys(tag_names))  # Remove duplicates while preserving order

    tags = []
    for name in tag_names:
        tag = Tag.query.filter_by(name=name).first()
        if not tag:
            base_slug = slugify(name)
            unique_slug = generate_unique_slug(base_slug, Tag)
            tag = Tag(name=name, slug=unique_slug)
            db.session.add(tag)
        tags.append(tag)
    return tags


@posts_bp.route("/")
@login_required
def list_posts():
    """List all posts for current user.

    Shows both drafts and published posts.

    Returns:
        Response: Rendered template with posts list
    """
    posts = (
        Post.query.filter_by(user_id=current_user.id)
        .order_by(Post.created_at.desc())
        .all()
    )
    return render_template("posts/list.html", posts=posts)


@posts_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_post():
    """Create a new post.

    GET: Show post creation form
    POST: Create new post from form data

    Returns:
        Response: Rendered form template or redirect to post detail
    """
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body_markdown = request.form.get("body", "").strip()
        is_draft = "is_draft" in request.form
        tag_string = request.form.get("tags", "").strip()

        if not title or not body_markdown:
            flash("Title and body are required.", "error")
            return render_template("posts/edit.html", post=None)

        body_html = markdown_to_html(body_markdown)
        tags = parse_tags(tag_string)

        base_slug = slugify(title)
        unique_slug = generate_unique_slug(base_slug, Post)

        post = Post(
            user_id=current_user.id,
            title=title,
            slug=unique_slug,
            body_markdown=body_markdown,
            body_html=body_html,
            is_draft=is_draft,
            tags=tags,
        )
        db.session.add(post)
        db.session.commit()

        flash("Post created successfully.", "success")
        return redirect(url_for("posts.view_post", post_id=post.id))

    return render_template("posts/edit.html", post=None)


@posts_bp.route("/<int:post_id>")
def view_post(post_id):
    """View a single post by ID.

    Public posts are visible to everyone, drafts only to the author.

    Args:
        post_id: Post ID

    Returns:
        Response: Rendered template with post detail
    """
    post = Post.query.get_or_404(post_id)

    # Check access: drafts only visible to author
    if post.is_draft and (
        not current_user.is_authenticated or current_user.id != post.user_id
    ):
        abort(403)

    return render_template("posts/view.html", post=post)


@posts_bp.route("/<slug>")
def view_post_by_slug(slug):
    """View a single post by slug.

    Public posts are visible to everyone, drafts only to the author.

    Args:
        slug: Post slug

    Returns:
        Response: Rendered template with post detail
    """
    post = Post.query.filter_by(slug=slug).first_or_404()

    # Check access: drafts only visible to author
    if post.is_draft and (
        not current_user.is_authenticated or current_user.id != post.user_id
    ):
        abort(403)

    return render_template("posts/view.html", post=post)


@posts_bp.route("/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    """Edit an existing post.

    GET: Show post edit form
    POST: Update post from form data

    Args:
        post_id: Post ID

    Returns:
        Response: Rendered form template or redirect to post detail
    """
    post = Post.query.get_or_404(post_id)

    # Check ownership
    if post.user_id != current_user.id:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body_markdown = request.form.get("body", "").strip()
        is_draft = "is_draft" in request.form
        tag_string = request.form.get("tags", "").strip()

        if not title or not body_markdown:
            flash("Title and body are required.", "error")
            return render_template("posts/edit.html", post=post)

        # Update slug if title changed
        if post.title != title:
            base_slug = slugify(title)
            unique_slug = generate_unique_slug(base_slug, Post, exclude_id=post.id)
            post.slug = unique_slug

        post.title = title
        post.body_markdown = body_markdown
        post.body_html = markdown_to_html(body_markdown)
        post.is_draft = is_draft
        post.tags = parse_tags(tag_string)

        # Invalidate AI cache when post content changes
        post.summary_cached = None
        post.ai_tags_cached = None

        db.session.commit()

        flash("Post updated successfully.", "success")
        return redirect(url_for("posts.view_post", post_id=post.id))

    # Pre-populate tags for editing
    tag_string = ", ".join([tag.name for tag in post.tags])
    return render_template("posts/edit.html", post=post, tag_string=tag_string)


@posts_bp.route("/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    """Delete a post.

    Args:
        post_id: Post ID

    Returns:
        Response: Redirect to posts list
    """
    post = Post.query.get_or_404(post_id)

    # Check ownership
    if post.user_id != current_user.id:
        abort(403)

    db.session.delete(post)
    db.session.commit()

    flash("Post deleted successfully.", "success")
    return redirect(url_for("posts.list_posts"))
