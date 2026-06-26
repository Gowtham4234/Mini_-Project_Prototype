# 📖 Technical Documentation

## System Architecture

### Overview
PhishGuard follows a modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Browser (Frontend)                    │
│  HTML5 | CSS3 | JavaScript | Bootstrap 5 | Chart.js         │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/HTTPS
┌──────────────────────▼──────────────────────────────────────┐
│              Flask Application Server                        │
│  Routes | Request Handling | Session Management             │
├─────────────────────────────────────────────────────────────┤
│  Authentication Layer      │  Detection Layer               │
│  ├─ Login/Signup          │  ├─ Email Analysis             │
│  ├─ Session Management    │  ├─ Feedback Processing       │
│  └─ Password Hashing      │  └─ Model Retraining          │
├─────────────────────────────────────────────────────────────┤
│              ML & Data Processing Layer                      │
│  AEPDF Framework | Text Processing | Feature Extraction    │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                  Data & Persistence                          │
│  SQLite Database | SQLAlchemy ORM | Model Storage          │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer

**Technologies:**
- Bootstrap 5 for responsive grid and components
- Chart.js for data visualization
- Vanilla JavaScript for interactivity
- Font Awesome icons

**Key Pages:**
- Authentication (Login/Signup)
- Dashboard (Statistics & Trends)
- Detection (Email Analysis)
- Analytics (Model Performance)
- Management (Email History, Settings)

### 2. Flask Backend

**Project Structure:**
```
app/
├── __init__.py          # Flask app factory
├── models.py            # SQLAlchemy models
├── mail_utils.py        # Email utilities
└── routes/
    ├── auth.py          # Authentication endpoints
    ├── dashboard.py     # Dashboard endpoints
    ├── detection.py     # Detection endpoints
    └── api.py           # RESTful API
```

**Key Features:**
- Blueprint-based modular design
- Flask-Login for authentication
- SQLAlchemy ORM for database
- Session-based security
- RESTful API endpoints

### 3. Machine Learning Layer

#### AEPDF Framework Architecture

```
Email Input
    │
    ├─ Text Processing
    │   ├─ HTML tag removal
    │   ├─ URL extraction
    │   ├─ Lowercasing
    │   └─ Tokenization
    │
    ├─ Feature Extraction
    │   ├─ TF-IDF Vectorization (5000 features)
    │   │   └─ N-grams: 1-2
    │   │   └─ Min DF: 2, Max DF: 0.9
    │   └─ Numeric Features
    │       ├─ URL count
    │       ├─ Sender legitimacy
    │       ├─ Subject length
    │       ├─ Body length
    │       └─ Suspicious keywords count
    │
    ├─ Ensemble Voting
    │   ├─ Random Forest (60% weight)
    │   ├─ Gradient Boosting (25% weight)
    │   └─ Logistic Regression (15% weight)
    │
    └─ Output
        ├─ Classification (Phishing/Legitimate)
        ├─ Confidence Score
        ├─ Risk Level
        └─ Probability Distribution
```

#### Algorithm Details

**Random Forest:**
```python
RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42
)
```
- Handles non-linear relationships
- Provides feature importance
- Robust to outliers
- Parallel processing capable

**Gradient Boosting:**
```python
GradientBoostingClassifier(
    n_estimators=100,
    learning_rate=0.1,
    max_depth=7,
    min_samples_split=5
)
```
- Sequential error correction
- Captures complex patterns
- High predictive power
- Slower training but better accuracy

**Logistic Regression:**
```python
LogisticRegression(
    max_iter=1000,
    random_state=42
)
```
- Linear decision boundary
- Fast prediction
- Interpretable coefficients
- Baseline model

**Ensemble Voting:**
```python
VotingClassifier(
    estimators=[
        ('rf', RandomForestClassifier),
        ('gb', GradientBoostingClassifier),
        ('lr', LogisticRegression)
    ],
    voting='soft',
    weights=[0.6, 0.25, 0.15]
)
```
- Soft voting uses probability averaging
- Custom weights optimize accuracy
- Combines strengths of all models

### 4. Database Models

#### User Model
```python
User:
  - id: Primary key
  - username: Unique identifier
  - email: Contact email
  - password_hash: Hashed password
  - created_at: Registration timestamp
  - last_login: Last access time
  - is_active: Account status
```

#### Email Model
```python
Email:
  - id: Primary key
  - user_id: Foreign key to User
  - sender: Email sender
  - subject: Email subject
  - body: Email body text
  - urls: Extracted URLs (JSON)
  - received_date: When email was received
  - prediction: Classification result
  - confidence_score: Confidence percentage
  - is_user_feedback: Has user feedback flag
  - user_feedback: User's classification
  - email_hash: Deduplication hash
```

#### UserFeedback Model
```python
UserFeedback:
  - id: Primary key
  - user_id: Foreign key to User
  - email_id: Foreign key to Email
  - feedback: User's assessment
  - created_at: Feedback timestamp
```

#### ModelMetrics Model
```python
ModelMetrics:
  - id: Primary key
  - accuracy: Classification accuracy
  - precision: Positive prediction accuracy
  - recall: True positive detection rate
  - f1_score: Harmonic mean of precision/recall
  - total_samples: Emails evaluated
  - true_positives: Correctly identified phishing
  - false_positives: Legitimate marked as phishing
  - true_negatives: Correctly identified legitimate
  - false_negatives: Phishing marked as legitimate
  - created_at: Evaluation timestamp
```

## Data Flow

### 1. Email Analysis Flow
```
User Input
    ↓
Request Handler (detection.py)
    ↓
Email Preprocessing
    ├─ Clean text
    ├─ Extract URLs
    ├─ Extract email addresses
    └─ Normalize content
    ↓
Feature Extraction
    ├─ TF-IDF vectorization
    ├─ Numeric features calculation
    └─ Feature scaling
    ↓
AEPDF Ensemble Prediction
    ├─ Random Forest prediction
    ├─ Gradient Boosting prediction
    ├─ Logistic Regression prediction
    └─ Soft voting combination
    ↓
Store in Database
    ├─ Email record
    ├─ Prediction result
    ├─ Confidence score
    └─ Risk assessment
    ↓
Response to User
    └─ Display results
```

### 2. Feedback & Retraining Flow
```
User Marks Email
    ↓
Store Feedback
    ├─ In UserFeedback table
    └─ Update Email record
    ↓
Check Feedback Count
    ├─ If < 10: Continue
    └─ If ≥ 10: Ready for retraining
    ↓
User Initiates Retraining
    ↓
Collect Training Data
    ├─ Get all feedback records
    ├─ Combine with original emails
    └─ Create training dataset
    ↓
Model Retraining
    ├─ Preprocess emails
    ├─ Extract features
    ├─ Train ensemble
    └─ Evaluate performance
    ↓
Save Updated Model
    ├─ Pickle model object
    ├─ Store metrics
    └─ Log performance
    ↓
User Notification
    └─ Display new metrics
```

## Text Preprocessing Pipeline

### Step 1: Cleaning
```python
def clean_text(text):
    # 1. Lowercase conversion
    text = text.lower()
    
    # 2. HTML tag removal
    text = re.sub(r'<[^>]+>', '', text)
    
    # 3. URL removal
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'www\.\S+', '', text)
    
    # 4. Email anonymization
    text = re.sub(r'\S+@\S+', 'EMAIL', text)
    
    # 5. Special character removal
    text = re.sub(r'[^a-z0-9\s]', '', text)
    
    # 6. Whitespace normalization
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text
```

### Step 2: Vectorization (TF-IDF)
```python
TfidfVectorizer(
    max_features=5000,      # Keep top 5000 features
    ngram_range=(1, 2),     # Unigrams + bigrams
    min_df=2,               # Ignore terms in <2 docs
    max_df=0.9,             # Ignore terms in >90% docs
    lowercase=True,
    stop_words='english'
)
```

### Step 3: Feature Scaling
```python
StandardScaler()  # Mean=0, Std=1 for numeric features
```

## Performance Metrics Explanation

### Accuracy
```
Formula: (TP + TN) / (TP + TN + FP + FN)
Meaning: Overall correctness of predictions
Target: High overall accuracy
```

### Precision
```
Formula: TP / (TP + FP)
Meaning: Of predicted phishing, how many are correct
Target: Minimize false positives (critical for email)
```

### Recall
```
Formula: TP / (TP + FN)
Meaning: Of actual phishing, how many detected
Target: Maximize phishing detection rate
```

### F1-Score
```
Formula: 2 * (Precision * Recall) / (Precision + Recall)
Meaning: Balanced measure of precision and recall
Target: Harmonic mean for balanced assessment
```

### False Positive Rate
```
Formula: FP / (FP + TN)
Meaning: Percentage of legitimate emails marked phishing
Target: Keep < 3% for user satisfaction
```

## Security Implementation

### Password Security
```python
# Hashing with Werkzeug
password_hash = generate_password_hash(password, method='pbkdf2:sha256')

# Verification
check_password_hash(password_hash, provided_password)
```

### Session Management
```python
# Configuration
PERMANENT_SESSION_LIFETIME = timedelta(days=7)
SESSION_COOKIE_SECURE = True        # HTTPS only
SESSION_COOKIE_HTTPONLY = True      # No JS access
SESSION_COOKIE_SAMESITE = 'Lax'     # CSRF protection
```

### Database Security
```python
# SQLAlchemy ORM prevents SQL injection
user = User.query.filter_by(email=email).first()  # Safe query

# Parameterized queries
Email.query.filter_by(user_id=current_user.id)    # Automatic escaping
```

## API Documentation

### Analysis Endpoint
```
POST /detection/analyze
Content-Type: multipart/form-data

Parameters:
  action: 'manual' | 'fetch' | 'upload'
  sender: Email sender (for manual)
  subject: Email subject (for manual)
  body: Email body (for manual)

Response:
  {
    "success": true,
    "prediction": "phishing" | "legitimate",
    "confidence_score": 85.5,
    "risk_level": "high",
    "email_id": 123,
    "probabilities": {
      "legitimate": 14.5,
      "phishing": 85.5
    }
  }
```

### Feedback Endpoint
```
POST /api/feedback
Content-Type: application/json

Payload:
  {
    "email_id": 123,
    "feedback": "safe" | "phishing"
  }

Response:
  {
    "success": true,
    "message": "Feedback submitted successfully"
  }
```

### Metrics Endpoint
```
GET /api/metrics

Response:
  {
    "accuracy": 94.5,
    "precision": 93.2,
    "recall": 92.8,
    "f1_score": 93.0,
    "total_samples": 150,
    "true_positives": 42,
    "false_positives": 3,
    "true_negatives": 105,
    "false_negatives": 2,
    "false_positive_rate": 2.78,
    "false_negative_rate": 4.55
  }
```

## Configuration Management

### Development Config
```python
DEBUG = True
SQLALCHEMY_ECHO = True
SESSION_COOKIE_SECURE = False
```

### Production Config
```python
DEBUG = False
SQLALCHEMY_ECHO = False
SESSION_COOKIE_SECURE = True
```

### Environment Variables
```bash
FLASK_ENV=production
SECRET_KEY=<strong-random-key>
DATABASE_URL=mysql://user:pass@host/db
GMAIL_EMAIL=your-email@gmail.com
GMAIL_PASSWORD=app-password
```

## Scaling Considerations

### Database
- Use MySQL/PostgreSQL for production
- Implement indexing on user_id, created_at
- Archive old email records periodically
- Use database connection pooling

### ML Model
- Cache model in memory after first load
- Use Redis for session caching
- Implement batch prediction API
- Monitor memory usage

### Web Server
- Use Gunicorn with multiple workers
- Implement load balancing with Nginx
- Set up auto-scaling based on CPU/memory
- Use CDN for static assets

### Monitoring
- Log all predictions for audit
- Track model performance over time
- Alert on metrics degradation
- Monitor API response times

## Deployment Checklist

- [ ] Set production SECRET_KEY
- [ ] Use strong database credentials
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure SMTP for emails
- [ ] Set up database backups
- [ ] Configure logging and monitoring
- [ ] Run security tests
- [ ] Load test the system
- [ ] Set up CI/CD pipeline
- [ ] Document deployment steps

---

**For more details, see README.md and QUICKSTART.md**
