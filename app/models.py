from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    emails = db.relationship('Email', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    feedback_records = db.relationship('UserFeedback', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Email(db.Model):
    """Email data model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    sender = db.Column(db.String(255), nullable=False)
    subject = db.Column(db.String(500), nullable=False)
    body = db.Column(db.Text)
    urls = db.Column(db.Text)  # Stored as JSON string
    received_date = db.Column(db.DateTime, nullable=False)
    fetched_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Prediction results
    prediction = db.Column(db.String(20))  # 'phishing' or 'legitimate'
    confidence_score = db.Column(db.Float)
    is_user_feedback = db.Column(db.Boolean, default=False)
    user_feedback = db.Column(db.String(20))  # 'safe' or 'phishing' (user's manual classification)
    
    # Email metadata
    email_hash = db.Column(db.String(255), unique=True, index=True)  # For deduplication
    is_analyzed = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    feedback = db.relationship('UserFeedback', backref='email', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Email from {self.sender}>'


class UserFeedback(db.Model):
    """User feedback for model training"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    email_id = db.Column(db.Integer, db.ForeignKey('email.id'), nullable=False, index=True)
    feedback = db.Column(db.String(20), nullable=False)  # 'safe' or 'phishing'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Feedback {self.feedback}>'


class ModelMetrics(db.Model):
    """Store model performance metrics"""
    id = db.Column(db.Integer, primary_key=True)
    accuracy = db.Column(db.Float)
    precision = db.Column(db.Float)
    recall = db.Column(db.Float)
    f1_score = db.Column(db.Float)
    total_samples = db.Column(db.Integer)
    true_positives = db.Column(db.Integer)
    false_positives = db.Column(db.Integer)
    true_negatives = db.Column(db.Integer)
    false_negatives = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ModelMetrics - Accuracy: {self.accuracy}>'


class DashboardStats(db.Model):
    """Dashboard statistics cache"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    total_emails_analyzed = db.Column(db.Integer, default=0)
    phishing_detected = db.Column(db.Integer, default=0)
    safe_emails = db.Column(db.Integer, default=0)
    accuracy = db.Column(db.Float, default=0.0)
    false_positive_rate = db.Column(db.Float, default=0.0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DashboardStats for user {self.user_id}>'
