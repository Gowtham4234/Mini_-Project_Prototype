"""
Test script to verify trained model integration with the prototype
"""

import os
import sys
import json

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ml_model.aepdf import AEPDF
from app import create_app
from app.models import db

def test_model_loading():
    """Test model loading from disk"""
    print("\n" + "="*60)
    print("TEST 1: Model Loading")
    print("="*60)
    
    model_path = 'ml_model/aepdf_model.pkl'
    
    if not os.path.exists(model_path):
        print(f"✗ Model file not found at {model_path}")
        return False
    
    try:
        model = AEPDF()
        model.load_model(model_path)
        
        if not model.is_trained:
            print("✗ Model loaded but not marked as trained")
            return False
        
        print(f"✓ Model loaded successfully from {model_path}")
        print(f"  - Model state: trained={model.is_trained}")
        print(f"  - Ensemble type: {type(model.ensemble).__name__}")
        print(f"  - TF-IDF features: {model.tfidf.max_features}")
        return True
        
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_model_prediction():
    """Test model prediction capability"""
    print("\n" + "="*60)
    print("TEST 2: Model Prediction")
    print("="*60)
    
    try:
        model = AEPDF()
        model.load_model('ml_model/aepdf_model.pkl')
        
        # Test with legitimate email
        result_legit = model.predict(
            subject="Your account activity",
            body="Hi, we noticed a login from a new device. Please verify if this was you.",
            sender="security@github.com"
        )
        
        print(f"✓ Legitimate email prediction:")
        print(f"  - Prediction: {result_legit['prediction']}")
        print(f"  - Confidence: {result_legit['confidence_score']}%")
        print(f"  - Risk Level: {result_legit['risk_level']}")
        
        # Test with phishing email
        result_phishing = model.predict(
            subject="URGENT: Verify your account now!",
            body="Click here to verify your account: https://fake-bank-verify.com/verify?id=12345",
            sender="verify@secure-bank.net"
        )
        
        print(f"\n✓ Phishing email prediction:")
        print(f"  - Prediction: {result_phishing['prediction']}")
        print(f"  - Confidence: {result_phishing['confidence_score']}%")
        print(f"  - Risk Level: {result_phishing['risk_level']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error during prediction: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_app_integration():
    """Test Flask app integration"""
    print("\n" + "="*60)
    print("TEST 3: Flask Application Integration")
    print("="*60)
    
    try:
        app = create_app('development')
        print(f"✓ Flask app created successfully")
        
        with app.app_context():
            # Check if model loading function works
            from app.routes.detection import load_model
            
            model = load_model()
            if model.is_trained:
                print(f"✓ Model loaded from Flask context")
                print(f"  - Model is trained: {model.is_trained}")
            else:
                print(f"✗ Model loaded but not trained")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error in app integration: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_batch_prediction():
    """Test batch prediction"""
    print("\n" + "="*60)
    print("TEST 4: Batch Prediction")
    print("="*60)
    
    try:
        model = AEPDF()
        model.load_model('ml_model/aepdf_model.pkl')
        
        emails = [
            {
                'subject': 'Welcome to GitHub',
                'body': 'Your account has been created successfully',
                'sender': 'noreply@github.com'
            },
            {
                'subject': 'Confirm your identity now!',
                'body': 'Your account may have been compromised. Click here immediately: http://phishing-site.com',
                'sender': 'security@paypal-verify.com'
            },
            {
                'subject': 'Project update',
                'body': 'The project documentation has been updated. Check the latest changes.',
                'sender': 'team@company.com'
            }
        ]
        
        predictions = model.batch_predict(emails)
        
        print(f"✓ Batch prediction completed for {len(predictions)} emails")
        for i, pred in enumerate(predictions):
            print(f"  Email {i+1}: {pred['prediction']} (confidence: {pred['confidence_score']}%)")
        
        return True
        
    except Exception as e:
        print(f"✗ Error in batch prediction: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("AEPDF Model Integration Test Suite")
    print("="*60)
    
    results = {
        'Model Loading': test_model_loading(),
        'Model Prediction': test_model_prediction(),
        'Flask Integration': test_app_integration(),
        'Batch Prediction': test_batch_prediction()
    }
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All integration tests passed! Model is correctly linked and functional.")
        return 0
    else:
        print("\n✗ Some tests failed. Please review the errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
