"""Flask application factory"""

from flask import Flask
from flask_login import LoginManager
from config import config
from app.models import db, User


def create_app(config_name='development'):
    """Create and configure Flask application"""
    
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize login manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create application context and create tables
    with app.app_context():
        db.create_all()
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.detection import detection_bp
    from app.routes.api import api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(detection_bp, url_prefix='/detection')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Add custom Jinja2 filters
    @app.template_filter('split')
    def split_filter(s, sep=','):
        """Custom split filter for Jinja2 templates"""
        if not s:
            return []
        return s.split(sep)
    
    @app.template_filter('fromjson')
    def fromjson_filter(s):
        """Parse JSON string in templates"""
        import json
        try:
            if isinstance(s, str):
                return json.loads(s)
            return s
        except:
            return []
    
    # Main route
    @app.route('/')
    def index():
        from flask import redirect, url_for
        from flask_login import current_user
        
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.main'))
        return redirect(url_for('auth.login'))
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Internal server error'}, 500
    
    return app
