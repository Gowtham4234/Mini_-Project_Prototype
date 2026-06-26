"""
Email utility module for Gmail integration and email handling
"""

import imaplib
import email
from email.header import decode_header
from datetime import datetime
import hashlib
import json
import re


class GmailIntegration:
    """Handle Gmail IMAP integration"""
    
    def __init__(self, email_address, password):
        """Initialize Gmail connection"""
        self.email_address = email_address
        self.password = password
        self.imap_server = None
        self.is_connected = False
    
    def connect(self):
        """Connect to Gmail via IMAP"""
        try:
            self.imap_server = imaplib.IMAP4_SSL('imap.gmail.com')
            self.imap_server.login(self.email_address, self.password)
            self.is_connected = True
            return True
        except Exception as e:
            print(f"Gmail connection error: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from Gmail"""
        if self.imap_server:
            try:
                self.imap_server.close()
                self.imap_server.logout()
            except:
                pass
            self.is_connected = False
    
    def fetch_emails(self, max_count=50):
        """Fetch emails from Gmail inbox"""
        if not self.is_connected:
            return []
        
        try:
            # Select inbox
            self.imap_server.select('INBOX')
            
            # Search for emails
            status, messages = self.imap_server.search(None, 'ALL')
            
            if status != 'OK':
                return []
            
            email_ids = messages[0].split()[-max_count:]  # Get last max_count emails
            emails = []
            
            for email_id in reversed(email_ids):
                status, msg_data = self.imap_server.fetch(email_id, '(RFC822)')
                
                if status == 'OK':
                    email_obj = email.message_from_bytes(msg_data[0][1])
                    email_dict = self._parse_email(email_obj)
                    if email_dict:
                        emails.append(email_dict)
            
            return emails
        
        except Exception as e:
            print(f"Error fetching emails: {e}")
            return []
    
    def _parse_email(self, email_message):
        """Parse email message into dictionary"""
        try:
            # Extract sender
            sender = email_message.get('From', '')
            
            # Extract subject
            subject, encoding = decode_header(email_message.get('Subject', ''))
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or 'utf-8', errors='ignore')
            
            # Extract body
            body = ""
            if email_message.is_multipart():
                for part in email_message.walk():
                    if part.get_content_type() == 'text/plain':
                        payload = part.get_payload(decode=True)
                        body = payload.decode(part.get_content_charset() or 'utf-8', errors='ignore')
                        break
            else:
                payload = email_message.get_payload(decode=True)
                if payload:
                    body = payload.decode(email_message.get_content_charset() or 'utf-8', errors='ignore')
            
            # Extract date
            date_str = email_message.get('Date', '')
            received_date = self._parse_date(date_str)
            
            # Extract URLs
            urls = self._extract_urls(body)
            
            # Create hash for deduplication
            email_hash = hashlib.md5(f"{sender}{subject}{received_date}".encode()).hexdigest()
            
            return {
                'sender': sender,
                'subject': subject,
                'body': body,
                'urls': urls,
                'received_date': received_date,
                'email_hash': email_hash,
                'raw_content': email_message
            }
        
        except Exception as e:
            print(f"Error parsing email: {e}")
            return None
    
    def _parse_date(self, date_str):
        """Parse email date string"""
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except:
            return datetime.utcnow()
    
    def _extract_urls(self, text):
        """Extract URLs from email body"""
        if not text:
            return []
        
        url_pattern = re.compile(r'https?://\S+|www\.\S+')
        urls = url_pattern.findall(text)
        return urls


class MockGmailIntegration:
    """Mock Gmail integration for testing without real Gmail credentials"""
    
    @staticmethod
    def generate_sample_emails():
        """Generate sample emails for demonstration"""
        sample_emails = [
            {
                'sender': 'noreply@amazon.com',
                'subject': 'Your Amazon account requires urgent verification',
                'body': '''Dear Customer,

We have detected unusual activity on your Amazon account. 
Please verify your account immediately by clicking the link below:

https://amazon-verify-account-secure.com/verify

Click here to verify now!

If you did not initiate this, please contact us immediately.

Best regards,
Amazon Security Team''',
                'urls': ['https://amazon-verify-account-secure.com/verify'],
                'received_date': datetime.utcnow(),
                'email_hash': hashlib.md5(b'phishing1').hexdigest(),
                'label': 1  # Phishing
            },
            {
                'sender': 'notifications@github.com',
                'subject': 'You have a new notification on GitHub',
                'body': '''Hi there,

You have 1 new notification on GitHub.

Repository: awesome-project
Action: Someone commented on your pull request

View your notification: https://github.com/notifications

Thanks,
GitHub''',
                'urls': ['https://github.com/notifications'],
                'received_date': datetime.utcnow(),
                'email_hash': hashlib.md5(b'legitimate1').hexdigest(),
                'label': 0  # Legitimate
            },
            {
                'sender': 'verify@microsoft.com',
                'subject': 'Verify your Microsoft account - Action required',
                'body': '''You have received this email because there has been unusual activity on your account.

To protect your account, please verify your information:
https://microsoft-account-verification-secure.net/verify.php?id=12345

Do this now to avoid account suspension.

Microsoft Account Security''',
                'urls': ['https://microsoft-account-verification-secure.net/verify.php?id=12345'],
                'received_date': datetime.utcnow(),
                'email_hash': hashlib.md5(b'phishing2').hexdigest(),
                'label': 1  # Phishing
            },
            {
                'sender': 'contact@medium.com',
                'subject': 'Your article was just published!',
                'body': '''Congratulations! Your article "Getting started with Python" has been published on Medium.

You can view it here: https://medium.com/@yourname/article

Thanks for contributing to the community!

Best regards,
Medium Team''',
                'urls': ['https://medium.com/@yourname/article'],
                'received_date': datetime.utcnow(),
                'email_hash': hashlib.md5(b'legitimate2').hexdigest(),
                'label': 0  # Legitimate
            }
        ]
        
        return sample_emails


class EmailDataProcessor:
    """Process and validate email data"""
    
    @staticmethod
    def validate_email_format(email_str):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email_str) is not None
    
    @staticmethod
    def extract_domain_from_email(email_str):
        """Extract domain from email address"""
        try:
            return email_str.split('@')[1]
        except:
            return ""
    
    @staticmethod
    def check_suspicious_sender(sender):
        """Check if sender appears suspicious"""
        suspicious_patterns = [
            'verify', 'confirm', 'update', 'secure', 'alert',
            'urgent', 'click', 'action required', 'validate'
        ]
        
        sender_lower = sender.lower()
        for pattern in suspicious_patterns:
            if pattern in sender_lower:
                return True
        
        return False
