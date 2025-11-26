# pylint: disable=cyclic-import

"""Main blueprint module."""

from flask import Blueprint

main_bp = Blueprint("main", __name__, template_folder="templates")

from app.main import routes  # pylint: disable=wrong-import-position
