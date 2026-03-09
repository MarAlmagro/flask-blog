# pylint: disable=cyclic-import

"""Posts blueprint module."""

from flask import Blueprint

posts_bp = Blueprint("posts", __name__, template_folder="templates")

from app.posts import routes  # pylint: disable=wrong-import-position
