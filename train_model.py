"""
Training script for AEPDF model using the Phishing_Email.csv dataset
Optimized version for faster training
"""

import os
import sys
import pandas as pd
import numpy as np
from ml_model.aepdf import AEPDF
import re

def load_training_data_from_csv(csv_path, max_samples=None):
    """
    Load training data from CSV file and convert to required format
    
    Expected CSV columns: "Email Text", "Email Type"
    """
    try:
        df = pd.read_csv(csv_path)
        print(f"✓ Loaded CSV with {len(df)} emails")
        
        # Check for required columns
        if "Email Text" not in df.columns or "Email Type" not in df.columns:
            raise ValueError("CSV must contain 'Email Text' and 'Email Type' columns")
        
        emails_list = []
        
        for idx, row in df.iterrows():
            email_text = str(row['Email Text']).strip()
            email_type = str(row['Email Type']).strip()
            
            # Skip empty emails
            if not email_text or len(email_text) < 10:
                continue
            
            # Convert label: "Safe Email" -> 0, "Phishing Email" -> 1
            if 'Safe' in email_type:
                label = 0
            elif 'Phishing' in email_type:
                label = 1
            else:
                continue  # Skip unknown types
            
            # Extract subject (first line or first 100 chars)
            lines = email_text.split('\n')
            subject = lines[0][:200] if lines else email_text[:200]
            
            email_dict = {
                'subject': subject,
                'body': email_text,
                'sender': 'unknown@email.com',  # Not available in CSV
                'label': label
            }
            
            emails_list.append(email_dict)
        
        # Optionally limit samples for faster training
        if max_samples and len(emails_list) > max_samples:
            # Stratified sampling to maintain class balance
            legitimate = [e for e in emails_list if e['label'] == 0]
            phishing = [e for e in emails_list if e['label'] == 1]
            
            # Calculate ratio
            ratio = len(phishing) / len(legitimate)
            phishing_count = int(max_samples * ratio / (1 + ratio))
            legitimate_count = max_samples - phishing_count
            
            emails_list = legitimate[:legitimate_count] + phishing[:phishing_count]
            print(f"✓ Using subset of {len(emails_list)} emails for faster training")
        
        print(f"✓ Processed {len(emails_list)} valid emails")
        print(f"  - Legitimate (label 0): {sum(1 for e in emails_list if e['label'] == 0)}")
        print(f"  - Phishing (label 1): {sum(1 for e in emails_list if e['label'] == 1)}")
        
        return emails_list
    
    except Exception as e:
        print(f"✗ Error loading CSV: {e}")
        raise

def train_model(use_full_dataset=False):
    """
    Train the AEPDF model with dataset
    
    Args:
        use_full_dataset: If True, use all data. If False, use subset for faster training.
    """
    
    print("=" * 60)
    print("AEPDF Model Training")
    print("=" * 60)
    
    # Load training data
    print("\n[1/4] Loading training data...")
    csv_path = os.path.join('app', 'dataset', 'Phishing_Email.csv')
    
    if not os.path.exists(csv_path):
        print(f"✗ CSV file not found at {csv_path}")
        sys.exit(1)
    
    # Use subset for faster training (3000 samples for demo)
    # Change to None to use all data
    max_samples = None if use_full_dataset else 3000
    training_data = load_training_data_from_csv(csv_path, max_samples=max_samples)
    
    if len(training_data) == 0:
        print("✗ No valid training data found in CSV")
        sys.exit(1)
    
    # Create and train model
    print("\n[2/4] Creating and training AEPDF model...")
    print("  Training ensemble with:")
    print("  - Random Forest (60% weight)")
    print("  - Gradient Boosting (25% weight)")
    print("  - Logistic Regression (15% weight)")
    print("  (This may take 2-5 minutes depending on dataset size)")
    
    try:
        model = AEPDF()
        model.train(training_data)
        print("✓ Model trained successfully")
    except Exception as e:
        print(f"✗ Error training model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Evaluate model
    print("\n[3/4] Evaluating model performance...")
    try:
        metrics = model.evaluate(training_data)
        
        print(f"✓ Model evaluation complete:")
        print(f"  - Accuracy:  {metrics['accuracy']*100:.2f}%")
        print(f"  - Precision: {metrics['precision']*100:.2f}%")
        print(f"  - Recall:    {metrics['recall']*100:.2f}%")
        print(f"  - F1-Score:  {metrics['f1_score']*100:.2f}%")
        print(f"\n  Confusion Matrix:")
        print(f"  - True Positives:  {metrics['true_positives']}")
        print(f"  - True Negatives:  {metrics['true_negatives']}")
        print(f"  - False Positives: {metrics['false_positives']}")
        print(f"  - False Negatives: {metrics['false_negatives']}")
        
    except Exception as e:
        print(f"✗ Error evaluating model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Save model
    print("\n[4/4] Saving trained model...")
    try:
        model_path = os.path.join('ml_model', 'aepdf_model.pkl')
        os.makedirs('ml_model', exist_ok=True)
        model.save_model(model_path)
        print(f"✓ Model saved to: {model_path}")
    except Exception as e:
        print(f"✗ Error saving model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✓ Training complete!")
    print("=" * 60)
    if not use_full_dataset:
        print("\nNote: Trained on 3000 email subset for demonstration.")
        print("For production: python train_model.py --full")
    print("\nModel ready for inference. Start the application with:")
    print("  python run.py")
    print("=" * 60)

if __name__ == '__main__':
    use_full = '--full' in sys.argv or 'full' in sys.argv
    try:
        train_model(use_full_dataset=use_full)
    except Exception as e:
        print(f"\n✗ Training failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

