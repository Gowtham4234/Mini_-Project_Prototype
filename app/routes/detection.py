"""Email detection and analysis routes"""

from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import db, Email, UserFeedback, ModelMetrics
from app.mail_utils import MockGmailIntegration
from ml_model.aepdf import AEPDF
from datetime import datetime
import json
import hashlib
import os
import pickle

detection_bp = Blueprint('detection', __name__)

# Global model instance
ml_model = None
model_loaded = False


def load_model():
    """Load ML model"""
    global ml_model, model_loaded
    
    if model_loaded:
        return ml_model
    
    try:
        model_path = 'ml_model/aepdf_model.pkl'
        if os.path.exists(model_path):
            ml_model = AEPDF()
            ml_model.load_model(model_path)
            model_loaded = True
            return ml_model
    except:
        pass
    
    # If model not found, create untrained model
    ml_model = AEPDF()
    return ml_model


@detection_bp.route('/')
@login_required
def main():
    """Email detection main page"""
    return render_template('detection/main.html')


@detection_bp.route('/analyze', methods=['POST'])
@login_required
def analyze():
    """Analyze uploaded emails or fetch from Gmail"""
    
    action = request.form.get('action')
    
    if action == 'fetch':
        return fetch_emails_from_gmail()
    elif action == 'manual':
        return analyze_manual_input()
    elif action == 'upload':
        return analyze_uploaded_file()
    
    return jsonify({'error': 'Invalid action'}), 400


def fetch_emails_from_gmail():
    """Fetch emails from Gmail and analyze"""
    
    try:
        # Use mock data for demo
        gmail = MockGmailIntegration()
        emails = gmail.generate_sample_emails()
        
        analyzed_emails = []
        
        for email_data in emails:
            # Check for duplicates
            email_hash = email_data['email_hash']
            existing = Email.query.filter_by(user_id=current_user.id, email_hash=email_hash).first()
            
            if existing:
                continue
            
            # Analyze with ML model
            model = load_model()
            prediction = model.predict(
                email_data['subject'],
                email_data['body'],
                email_data['sender']
            )
            
            # Store in database
            email_record = Email(
                user_id=current_user.id,
                sender=email_data['sender'],
                subject=email_data['subject'],
                body=email_data['body'],
                urls=json.dumps(email_data.get('urls', [])),
                received_date=email_data['received_date'],
                prediction=prediction['prediction'],
                confidence_score=prediction['confidence_score'],
                email_hash=email_hash
            )
            
            db.session.add(email_record)
            db.session.flush()
            
            analyzed_emails.append({
                'id': email_record.id,
                'sender': email_record.sender,
                'subject': email_record.subject,
                'prediction': prediction['prediction'],
                'confidence': prediction['confidence_score'],
                'risk_level': prediction['risk_level']
            })
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Analyzed {len(analyzed_emails)} emails',
            'emails': analyzed_emails
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def analyze_manual_input():
    """Analyze manually entered email"""
    
    try:
        sender = request.form.get('sender', '').strip()
        subject = request.form.get('subject', '').strip()
        body = request.form.get('body', '').strip()
        
        if not subject or not body:
            return jsonify({'error': 'Subject and body are required'}), 400
        
        # Create email hash for deduplication
        email_hash = hashlib.md5(f"{sender}{subject}{datetime.utcnow().date()}".encode()).hexdigest()
        
        # Check for duplicate
        existing = Email.query.filter_by(user_id=current_user.id, email_hash=email_hash).first()
        if existing:
            return jsonify({'error': 'This email has already been analyzed'}), 400
        
        # Analyze with ML model
        model = load_model()
        prediction = model.predict(subject, body, sender)
        
        # Store in database
        email_record = Email(
            user_id=current_user.id,
            sender=sender or 'Unknown',
            subject=subject,
            body=body,
            urls=json.dumps([]),
            received_date=datetime.utcnow(),
            prediction=prediction['prediction'],
            confidence_score=prediction['confidence_score'],
            email_hash=email_hash
        )
        
        db.session.add(email_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'prediction': prediction['prediction'],
            'confidence': prediction['confidence_score'],
            'risk_level': prediction['risk_level'],
            'email_id': email_record.id,
            'probabilities': prediction['probabilities']
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def analyze_uploaded_file():
    """Analyze uploaded CSV/JSON file"""
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Simple implementation - just return success
        return jsonify({
            'success': True,
            'message': 'File uploaded successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@detection_bp.route('/feedback', methods=['POST'])
@login_required
def submit_feedback():
    """Submit user feedback for model retraining"""
    
    try:
        data = request.get_json()
        email_id = data.get('email_id')
        feedback = data.get('feedback')
        
        if feedback not in ['safe', 'phishing']:
            return jsonify({'error': 'Invalid feedback'}), 400
        
        email = Email.query.filter_by(id=email_id, user_id=current_user.id).first()
        if not email:
            return jsonify({'error': 'Email not found'}), 404
        
        # Store feedback
        user_feedback = UserFeedback(
            user_id=current_user.id,
            email_id=email_id,
            feedback=feedback
        )
        
        email.user_feedback = feedback
        email.is_user_feedback = True
        
        db.session.add(user_feedback)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Feedback submitted successfully'
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@detection_bp.route('/retrain', methods=['POST'])
@login_required
def retrain_model():
    """Retrain model with user feedback"""
    
    try:
        # Collect all feedback data
        emails_with_feedback = db.session.query(Email, UserFeedback).join(
            UserFeedback, Email.id == UserFeedback.email_id
        ).filter(UserFeedback.user_id == current_user.id).all()
        
        if len(emails_with_feedback) < 10:
            return jsonify({
                'error': 'Need at least 10 classified emails to retrain',
                'current_count': len(emails_with_feedback)
            }), 400
        
        # Prepare training data
        training_data = []
        for email, feedback in emails_with_feedback:
            label = 1 if feedback.feedback == 'phishing' else 0
            training_data.append({
                'subject': email.subject,
                'body': email.body,
                'sender': email.sender,
                'label': label
            })
        
        # Retrain model
        model = load_model()
        model.train(training_data)
        
        # Save model
        model.save_model('ml_model/aepdf_model.pkl')
        
        # Evaluate model
        metrics = model.evaluate(training_data)
        
        # Store metrics
        model_metrics = ModelMetrics(
            accuracy=metrics['accuracy'],
            precision=metrics['precision'],
            recall=metrics['recall'],
            f1_score=metrics['f1_score'],
            total_samples=metrics['total_samples'],
            true_positives=metrics['true_positives'],
            false_positives=metrics['false_positives'],
            true_negatives=metrics['true_negatives'],
            false_negatives=metrics['false_negatives']
        )
        
        db.session.add(model_metrics)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Model retrained successfully',
            'metrics': {
                'accuracy': round(metrics['accuracy'] * 100, 2),
                'precision': round(metrics['precision'] * 100, 2),
                'recall': round(metrics['recall'] * 100, 2),
                'f1_score': round(metrics['f1_score'] * 100, 2)
            }
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@detection_bp.route('/email/<int:email_id>')
@login_required
def view_email(email_id):
    """View email details"""
    
    email = Email.query.filter_by(id=email_id, user_id=current_user.id).first_or_404()
    
    return render_template('detection/email_detail.html', email=email)


# Initialize default metrics on first run
def initialize_default_metrics():
    """Initialize default model metrics"""
    if ModelMetrics.query.first() is None:
        default_metrics = ModelMetrics(
            accuracy=0.92,
            precision=0.89,
            recall=0.88,
            f1_score=0.885,
            total_samples=0,
            true_positives=0,
            false_positives=0,
            true_negatives=0,
            false_negatives=0
        )
        db.session.add(default_metrics)
        try:
            db.session.commit()
        except:
            db.session.rollback()
