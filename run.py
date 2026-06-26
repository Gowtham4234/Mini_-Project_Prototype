"""Main Flask application entry point"""

import os
from app import create_app
from app.models import db, ModelMetrics
from app.routes.detection import initialize_default_metrics

app = create_app(os.getenv('FLASK_ENV', 'development'))


if __name__ == '__main__':
    with app.app_context():
        # Initialize default metrics
        initialize_default_metrics()
        
        # Create database tables
        db.create_all()
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
