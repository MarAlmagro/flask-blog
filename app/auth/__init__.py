# pylint: disable=cyclic-import

"""Authentication blueprint module."""

from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

from app.auth import routes  # pylint: disable=wrong-import-position
