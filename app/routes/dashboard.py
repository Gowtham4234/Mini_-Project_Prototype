"""Dashboard routes"""

from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.models import db, Email, DashboardStats, ModelMetrics
from datetime import datetime, timedelta
import json

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def main():
    """Main dashboard page"""
    
    # Get user statistics
    total_emails = Email.query.filter_by(user_id=current_user.id).count()
    phishing_emails = Email.query.filter_by(user_id=current_user.id, prediction='phishing').count()
    safe_emails = Email.query.filter_by(user_id=current_user.id, prediction='legitimate').count()
    
    # Calculate accuracy
    analyzed_emails = Email.query.filter_by(user_id=current_user.id, is_analyzed=True).count()
    accuracy = 0
    if analyzed_emails > 0:
        # Get last model metrics
        metrics = ModelMetrics.query.order_by(ModelMetrics.created_at.desc()).first()
        if metrics:
            accuracy = metrics.accuracy * 100
    
    # Get recent emails
    recent_emails = Email.query.filter_by(user_id=current_user.id)\
        .order_by(Email.created_at.desc()).limit(10).all()
    
    # Get chart data for last 7 days
    chart_data = get_email_chart_data(current_user.id)
    
    return render_template('dashboard/main.html',
                           total_emails=total_emails,
                           phishing_emails=phishing_emails,
                           safe_emails=safe_emails,
                           accuracy=accuracy,
                           recent_emails=recent_emails,
                           chart_data=chart_data)


@dashboard_bp.route('/analytics')
@login_required
def analytics():
    """Analytics page"""
    
    # Get metrics
    metrics = ModelMetrics.query.order_by(ModelMetrics.created_at.desc()).first()
    
    if not metrics:
        metrics = {
            'accuracy': 0,
            'precision': 0,
            'recall': 0,
            'f1_score': 0,
            'true_positives': 0,
            'false_positives': 0,
            'true_negatives': 0,
            'false_negatives': 0
        }
    
    # Get emails by prediction
    phishing_count = Email.query.filter_by(user_id=current_user.id, prediction='phishing').count()
    legitimate_count = Email.query.filter_by(user_id=current_user.id, prediction='legitimate').count()
    
    # Get confidence distribution
    confidence_data = db.session.query(
        Email.confidence_score
    ).filter_by(user_id=current_user.id).all()
    
    return render_template('dashboard/analytics.html',
                           metrics=metrics,
                           phishing_count=phishing_count,
                           legitimate_count=legitimate_count,
                           confidence_data=confidence_data)


@dashboard_bp.route('/emails')
@login_required
def emails():
    """Emails management page"""
    
    page = request.args.get('page', 1, type=int)
    per_page = 15
    
    # Get emails with pagination
    emails_query = Email.query.filter_by(user_id=current_user.id)\
        .order_by(Email.created_at.desc())
    
    emails_pagination = emails_query.paginate(page=page, per_page=per_page)
    emails = emails_pagination.items
    
    return render_template('dashboard/emails.html',
                           emails=emails,
                           pagination=emails_pagination)


@dashboard_bp.route('/settings')
@login_required
def settings():
    """User settings page"""
    return render_template('dashboard/settings.html', user=current_user)


@dashboard_bp.route('/api/chart-data')
@login_required
def get_chart_data_api():
    """API endpoint for chart data"""
    data = get_email_chart_data(current_user.id)
    return jsonify(data)


def get_email_chart_data(user_id, days=7):
    """Get email statistics for chart"""
    
    data = {
        'labels': [],
        'phishing_counts': [],
        'safe_counts': [],
        'dates': []
    }
    
    # Get data for last N days
    for i in range(days, 0, -1):
        date = datetime.utcnow() - timedelta(days=i)
        date_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        date_end = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        phishing_count = Email.query.filter(
            Email.user_id == user_id,
            Email.prediction == 'phishing',
            Email.created_at >= date_start,
            Email.created_at <= date_end
        ).count()
        
        safe_count = Email.query.filter(
            Email.user_id == user_id,
            Email.prediction == 'legitimate',
            Email.created_at >= date_start,
            Email.created_at <= date_end
        ).count()
        
        label = date.strftime('%m/%d')
        data['labels'].append(label)
        data['phishing_counts'].append(phishing_count)
        data['safe_counts'].append(safe_count)
        data['dates'].append(date.isoformat())
    
    return data


@dashboard_bp.route('/api/stats')
@login_required
def get_stats_api():
    """API endpoint for dashboard stats"""
    
    total_emails = Email.query.filter_by(user_id=current_user.id).count()
    phishing_emails = Email.query.filter_by(user_id=current_user.id, prediction='phishing').count()
    safe_emails = Email.query.filter_by(user_id=current_user.id, prediction='legitimate').count()
    
    # Calculate false positive rate
    metrics = ModelMetrics.query.order_by(ModelMetrics.created_at.desc()).first()
    fpr = 0
    if metrics and (metrics.false_positives + metrics.true_negatives) > 0:
        fpr = (metrics.false_positives / (metrics.false_positives + metrics.true_negatives)) * 100
    
    return jsonify({
        'total_emails': total_emails,
        'phishing_emails': phishing_emails,
        'safe_emails': safe_emails,
        'false_positive_rate': round(fpr, 2)
    })
