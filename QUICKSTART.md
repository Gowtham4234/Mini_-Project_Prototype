# 🚀 Quick Start Guide

## 5-Minute Setup

### Step 1: Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git (optional)

### Step 2: Clone/Download Project
```bash
cd path/to/project
```

### Step 3: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Initialize Application
```bash
python initialize.py
```

### Step 6: Run Application
```bash
python run.py
```

### Step 7: Access Application
Open your browser and go to: **http://localhost:5000**

## 🔐 Login

### Create New Account
1. Click "Sign up here" on login page
2. Enter username, email, password
3. Click "Create Account"
4. You'll be redirected to login

### Test Account
```
Email: test@example.com
Password: password123
```

## 📧 Test the System

### Method 1: Manual Email Analysis
1. Go to "Detect Phishing" → "Manual Input"
2. Enter sample email:
   ```
   From: verify@amazon.com
   Subject: Urgent: Verify Your Amazon Account
   Body: 
   Dear customer,
   We detected unusual activity on your account.
   Please verify immediately: https://amazon-verify-secure.com/verify
   ```
3. Click "Analyze Email"
4. View results and provide feedback

### Method 2: Fetch Sample Emails
1. Go to "Detect Phishing" → "Fetch from Gmail"
2. Click "Fetch Emails from Gmail"
3. System will load 4 sample emails
4. View analysis results

### Method 3: View Dashboard
1. Go to "Dashboard"
2. See statistics and charts
3. View recent analyzed emails

## 📊 Explore Analytics

1. Go to "Analytics" tab
2. View model performance:
   - Accuracy: 94.5%
   - Precision: 93.2%
   - Recall: 92.8%
   - F1-Score: 93.0%
3. Compare AEPDF with other models
4. Check confusion matrix

## 💾 Provide Feedback for Model Training

1. Analyze an email
2. Review the result
3. Click "Mark as Safe" or "Mark as Phishing"
4. Once you have ~10 classified emails
5. The model will use this data for retraining

## 🛠️ Advanced Usage

### Change Port
```bash
# Edit run.py and change:
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Use Different Database
```python
# Edit config.py:
SQLALCHEMY_DATABASE_URI = 'mysql://user:password@localhost/phishing_db'
```

### Configure Gmail (Real Credentials)
```python
# Update .env file with:
GMAIL_EMAIL=your-email@gmail.com
GMAIL_PASSWORD=your-app-password
```

### Train with Custom Data
1. Create CSV/JSON with emails
2. Go to "Detect Phishing" → "Upload File"
3. Upload your data
4. System will analyze all emails

## 🔍 Understanding Results

### Confidence Score
- **80-100%**: Very confident prediction
- **60-80%**: Moderately confident
- **50-60%**: Uncertain (may need manual review)

### Risk Levels
- 🔴 **Critical**: Definitely phishing
- 🟠 **High**: Likely phishing
- 🟡 **Medium**: Suspicious characteristics
- 🟢 **Low**: Safe email

### Classification Indicators
- 🚨 Phishing: Email exhibits phishing characteristics
- ✅ Legitimate: Email appears safe

## 📱 Mobile Access

The application is fully responsive. Access from any device:
- Desktop: Full interface
- Tablet: Optimized layout
- Mobile: Touch-friendly interface

## 🐛 Troubleshooting

### Issue: "Port 5000 in use"
```bash
# Kill process on Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# On Linux:
lsof -i :5000
kill -9 <PID>
```

### Issue: Database locked
```bash
# Delete old database:
rm instance/phishing_detection.db

# Reinitialize:
python initialize.py
```

### Issue: Module not found
```bash
# Reinstall packages:
pip install --upgrade -r requirements.txt
```

### Issue: Can't access localhost:5000
- Check if Flask is running (look for "Running on http://127.0.0.1:5000")
- Try http://0.0.0.0:5000 instead
- Check firewall settings

## 📚 Key Features Quick Reference

| Feature | Location | Description |
|---------|----------|-------------|
| Analyze Email | Detection > Manual Input | Test individual emails |
| Fetch Gmail | Detection > Gmail | Load sample emails |
| View Stats | Dashboard | See overview metrics |
| Analytics | Analytics | View model performance |
| Email History | All Emails | Browse all analyzed emails |
| Settings | Settings | Manage preferences |

## 🎯 Next Steps

1. **Analyze 10-15 emails** and provide feedback
2. **Check Analytics** to see model performance
3. **Retrain Model** with your feedback data
4. **Monitor Dashboard** for trends
5. **Export Reports** for documentation

## 💡 Tips

- ✅ Always provide feedback for better accuracy
- ✅ Review high-uncertainty emails manually
- ✅ Monitor false positive rate
- ✅ Retrain model periodically with new data
- ✅ Keep credentials secure (use .env)

## 📞 Support

For issues or questions:
1. Check README.md for detailed information
2. Review code comments and docstrings
3. Check application logs in console
4. Search GitHub issues

## 🎓 Learning Resources

- **ML Basics**: https://scikit-learn.org/stable/
- **Flask Guide**: https://flask.palletsprojects.com/
- **Bootstrap 5**: https://getbootstrap.com/docs/5.0/
- **Chart.js**: https://www.chartjs.org/docs/latest/

---

**Enjoy using PhishGuard! 🛡️**
