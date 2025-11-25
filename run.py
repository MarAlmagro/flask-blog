"""Application entry point.

Run the Flask development server.
"""

import os

from app import create_app
from app.config import DevelopmentConfig, ProductionConfig

if __name__ == '__main__':
    env = os.environ.get('FLASK_ENV', 'development')
    config_class = ProductionConfig if env == 'production' else DevelopmentConfig

    app = create_app(config_class)
    app.run(debug=config_class.DEBUG)

