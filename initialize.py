"""
Initialize the application with sample data and pre-trained model
Run this script once to set up the application
"""

import os
import sys
from app import create_app
from app.models import db, ModelMetrics
from app.routes.detection import initialize_default_metrics
from ml_model.aepdf import AEPDF
from app.mail_utils import MockGmailIntegration

def initialize_app():
    """Initialize the application"""
    
    print("=" * 50)
    print("PhishGuard - Application Initialization")
    print("=" * 50)
    
    # Create Flask app
    print("\n[1/4] Creating Flask application...")
    app = create_app('development')
    
    with app.app_context():
        # Create database tables
        print("[2/4] Creating database tables...")
        db.create_all()
        print("✓ Database initialized")
        
        # Initialize default metrics
        print("[3/4] Initializing model metrics...")
        initialize_default_metrics()
        print("✓ Model metrics initialized")
        
        # Train initial model
        print("[4/4] Training initial AEPDF model...")
        try:
            # Generate training data
            gmail = MockGmailIntegration()
            training_data = gmail.generate_sample_emails()
            
            # Create and train model
            model = AEPDF()
            model.train(training_data)
            
            # Save model
            os.makedirs('ml_model', exist_ok=True)
            model.save_model('ml_model/aepdf_model.pkl')
            
            # Evaluate model
            metrics = model.evaluate(training_data)
            
            print(f"✓ Model trained successfully")
            print(f"  - Accuracy: {metrics['accuracy']*100:.2f}%")
            print(f"  - Precision: {metrics['precision']*100:.2f}%")
            print(f"  - Recall: {metrics['recall']*100:.2f}%")
            print(f"  - F1-Score: {metrics['f1_score']*100:.2f}%")
        
        except Exception as e:
            print(f"✗ Error training model: {e}")
            print("  Application will use untrained model")
    
    print("\n" + "=" * 50)
    print("✓ Application initialization complete!")
    print("=" * 50)
    print("\nYou can now run: python run.py")
    print("Then visit: http://localhost:5000")
    print("\nTest credentials:")
    print("  Email: test@example.com")
    print("  Password: password123")
    print("  (Or create a new account)")
    print("=" * 50)

if __name__ == '__main__':
    try:
        initialize_app()
    except Exception as e:
        print(f"\n✗ Initialization failed: {e}")
        sys.exit(1)
