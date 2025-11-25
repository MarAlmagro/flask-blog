"""Main routes module.

Handles basic pages like home/index.
"""

from flask import render_template

from app.main import main_bp


@main_bp.route('/')
def index():
    """Display home page.

    Returns:
        Response: Rendered template with home page
    """
    return render_template('main/index.html')

