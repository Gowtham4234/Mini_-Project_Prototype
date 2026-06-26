"""
Adaptive Ensemble-Based Phishing Detection Framework (AEPDF)

This module implements the AEPDF framework that combines:
- Random Forest
- Gradient Boosting Machine
- Logistic Regression

Using ensemble voting for robust phishing detection.
"""

import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import re
import warnings

warnings.filterwarnings('ignore')


class EmailPreprocessor:
    """Preprocess and extract features from emails"""
    
    def __init__(self):
        """Initialize the preprocessor"""
        self.url_pattern = re.compile(r'https?://\S+|www\.\S+')
        self.email_pattern = re.compile(r'\S+@\S+')
    
    def extract_urls(self, text):
        """Extract URLs from email body"""
        if not text:
            return []
        urls = self.url_pattern.findall(text)
        return urls
    
    def extract_emails(self, text):
        """Extract email addresses from text"""
        if not text:
            return []
        emails = self.email_pattern.findall(text)
        return emails
    
    def clean_text(self, text):
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove URLs (but keep domain info)
        text = re.sub(r'https?://\S+', '', text)
        text = re.sub(r'www\.\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', 'EMAIL', text)
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-z0-9\s]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def preprocess_email(self, subject, body, sender):
        """Preprocess complete email"""
        combined_text = f"{subject} {body}"
        cleaned_text = self.clean_text(combined_text)
        
        return {
            'cleaned_text': cleaned_text,
            'urls': self.extract_urls(body),
            'num_urls': len(self.extract_urls(body)),
            'emails': self.extract_emails(combined_text),
            'sender': sender,
            'subject_length': len(subject),
            'body_length': len(body)
        }


class AEPDF:
    """
    Adaptive Ensemble-Based Phishing Detection Framework
    
    Combines multiple algorithms using soft voting:
    - Random Forest (60% weight)
    - Gradient Boosting (25% weight)
    - Logistic Regression (15% weight)
    """
    
    def __init__(self, vectorizer_path=None, model_path=None):
        """Initialize the AEPDF framework"""
        
        self.vectorizer_path = vectorizer_path
        self.model_path = model_path
        self.preprocessor = EmailPreprocessor()
        
        # Initialize base learners
        self.rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        self.gb_model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=7,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        )
        
        self.lr_model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            n_jobs=-1
        )
        
        # Initialize ensemble with weighted voting
        self.ensemble = VotingClassifier(
            estimators=[
                ('rf', self.rf_model),
                ('gb', self.gb_model),
                ('lr', self.lr_model)
            ],
            voting='soft',
            weights=[0.6, 0.25, 0.15]
        )
        
        # TF-IDF Vectorizer
        self.tfidf = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.9,
            lowercase=True,
            stop_words='english'
        )
        
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def extract_features(self, email_data):
        """Extract features from preprocessed email"""
        features = {
            'num_urls': email_data.get('num_urls', 0),
            'sender_suspicious': 1 if '@' not in email_data.get('sender', '') else 0,
            'subject_length': email_data.get('subject_length', 0),
            'body_length': email_data.get('body_length', 0),
            'suspicious_keywords': self._count_suspicious_keywords(email_data['cleaned_text'])
        }
        return features
    
    def _count_suspicious_keywords(self, text):
        """Count suspicious keywords commonly found in phishing emails"""
        suspicious_keywords = [
            'verify', 'confirm', 'update', 'click', 'urgent', 'action required',
            'suspended', 'locked', 'compromise', 'unusual activity', 'suspicious',
            'expire', 'expired', 'reset', 'password', 'account', 'security',
            'alert', 'warning', 'problem', 'contact us', 'claim', 'prize'
        ]
        
        count = 0
        for keyword in suspicious_keywords:
            count += text.count(keyword)
        
        return count
    
    def prepare_training_data(self, emails_list):
        """Prepare data for training"""
        texts = []
        numeric_features = []
        labels = []
        
        for email in emails_list:
            # Text preprocessing
            preprocessed = self.preprocessor.preprocess_email(
                email['subject'],
                email['body'],
                email['sender']
            )
            texts.append(preprocessed['cleaned_text'])
            
            # Numeric features
            features = self.extract_features(preprocessed)
            numeric_features.append([
                features['num_urls'],
                features['sender_suspicious'],
                features['subject_length'],
                features['body_length'],
                features['suspicious_keywords']
            ])
            
            labels.append(email['label'])
        
        # Vectorize text
        tfidf_features = self.tfidf.fit_transform(texts).toarray()
        
        # Scale numeric features
        numeric_features = np.array(numeric_features)
        numeric_features_scaled = self.scaler.fit_transform(numeric_features)
        
        # Combine features
        X = np.hstack([tfidf_features, numeric_features_scaled])
        y = np.array(labels)
        
        return X, y
    
    def train(self, emails_list):
        """
        Train the AEPDF model
        
        Args:
            emails_list: List of dicts with keys: subject, body, sender, label (0=legitimate, 1=phishing)
        """
        X, y = self.prepare_training_data(emails_list)
        
        # Train ensemble
        self.ensemble.fit(X, y)
        self.is_trained = True
        
        return self
    
    def predict(self, subject, body, sender):
        """
        Predict if email is phishing or legitimate
        
        Returns:
            dict with prediction, confidence score, and risk level
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Preprocess
        preprocessed = self.preprocessor.preprocess_email(subject, body, sender)
        
        # Text features
        text = preprocessed['cleaned_text']
        tfidf_features = self.tfidf.transform([text]).toarray()
        
        # Numeric features
        features = self.extract_features(preprocessed)
        numeric_features = np.array([[
            features['num_urls'],
            features['sender_suspicious'],
            features['subject_length'],
            features['body_length'],
            features['suspicious_keywords']
        ]])
        numeric_features_scaled = self.scaler.transform(numeric_features)
        
        # Combine features
        X = np.hstack([tfidf_features, numeric_features_scaled])
        
        # Predict
        prediction = self.ensemble.predict(X)[0]
        probabilities = self.ensemble.predict_proba(X)[0]
        
        confidence = max(probabilities) * 100
        
        result = {
            'prediction': 'phishing' if prediction == 1 else 'legitimate',
            'confidence_score': round(confidence, 2),
            'is_phishing': bool(prediction),
            'probabilities': {
                'legitimate': round(probabilities[0] * 100, 2),
                'phishing': round(probabilities[1] * 100, 2)
            },
            'risk_level': self._calculate_risk_level(prediction, confidence)
        }
        
        return result
    
    def _calculate_risk_level(self, prediction, confidence):
        """Calculate risk level based on prediction and confidence"""
        if prediction == 0:  # Legitimate
            if confidence < 70:
                return 'medium'
            else:
                return 'low'
        else:  # Phishing
            if confidence > 90:
                return 'critical'
            elif confidence > 70:
                return 'high'
            else:
                return 'medium'
    
    def batch_predict(self, emails_list):
        """Predict multiple emails at once"""
        predictions = []
        for email in emails_list:
            pred = self.predict(email['subject'], email['body'], email['sender'])
            predictions.append(pred)
        return predictions
    
    def evaluate(self, emails_list):
        """Evaluate model performance"""
        X, y_true = self.prepare_training_data(emails_list)
        y_pred = self.ensemble.predict(X)
        
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1_score': f1_score(y_true, y_pred, zero_division=0),
            'confusion_matrix': confusion_matrix(y_true, y_pred).tolist()
        }
        
        # Calculate additional metrics
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        metrics['true_positives'] = int(tp)
        metrics['false_positives'] = int(fp)
        metrics['true_negatives'] = int(tn)
        metrics['false_negatives'] = int(fn)
        metrics['total_samples'] = len(y_true)
        
        return metrics
    
    def save_model(self, filepath):
        """Save trained model to disk"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'ensemble': self.ensemble,
            'tfidf': self.tfidf,
            'scaler': self.scaler,
            'preprocessor': self.preprocessor
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath):
        """Load trained model from disk"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.ensemble = model_data['ensemble']
        self.tfidf = model_data['tfidf']
        self.scaler = model_data['scaler']
        self.preprocessor = model_data['preprocessor']
        self.is_trained = True
