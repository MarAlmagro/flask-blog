"""Application entry point.

Run the Flask development server.
"""

import os

from app import create_app
from app.config import DevelopmentConfig, ProductionConfig

if __name__ == '__main__':
    env = os.environ.get('FLASK_ENV', 'development')
    if env == 'production':
        app = create_app(ProductionConfig)
        debug_flag = ProductionConfig.DEBUG
    else:
        app = create_app(DevelopmentConfig)
        debug_flag = DevelopmentConfig.DEBUG

    app.run(debug=debug_flag)
