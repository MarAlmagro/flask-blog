"""Application entry point.

Run the Flask development server.
"""

import os

from app import create_app
from app.config import DevelopmentConfig, ProductionConfig

if __name__ == "__main__":
    env = os.environ.get("FLASK_ENV", "development")
    if env == "production":
        app = create_app(ProductionConfig)
        DEBUG_FLAG = ProductionConfig.DEBUG
    else:
        app = create_app(DevelopmentConfig)
        DEBUG_FLAG = DevelopmentConfig.DEBUG

    app.run(debug=DEBUG_FLAG)
