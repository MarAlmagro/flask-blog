"""Posts routes module.

Handles CRUD operations for blog posts and tag management.
"""

import markdown
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Post, Tag
from app.posts import posts_bp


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

    tag_names = [name.strip() for name in tag_string.split(",") if name.strip()]
    tags = []
    for name in tag_names:
        tag = Tag.query.filter_by(name=name).first()
        if not tag:
            tag = Tag(name=name)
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

        post = Post(
            user_id=current_user.id,
            title=title,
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
    """View a single post.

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

        post.title = title
        post.body_markdown = body_markdown
        post.body_html = markdown_to_html(body_markdown)
        post.is_draft = is_draft
        post.tags = parse_tags(tag_string)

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
