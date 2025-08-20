# app.py
from flask import Flask, request, jsonify, redirect
import uuid
from email_service import DomainEmailService
from config1 import Config
from datetime import datetime

app = Flask(__name__)
app.secret_key = f"{uuid.uuid4()}"

email_service = DomainEmailService()
config = Config()

@app.route('/')
def index():
    return redirect('/app')

@app.route('/app')
def main_app():
    return jsonify({"app": "success", "auth_type": "domain_application_permissions"})

@app.route('/send-email', methods=['POST'])
def send_email():
    try:
        # Get request data
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['from', 'to', 'subject', 'html']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'status': 'error',
                    'message': f'Missing required field: {field}'
                }), 400
        
        # Map 'from' parameter to actual email addresses
        from_type = data['from'].lower()
        if from_type == 'sales':
            from_email = config.SALES_EMAIL
        elif from_type == 'support':
            from_email = config.SUPPORT_EMAIL
        else:
            # Assume it's a direct email address
            from_email = data['from']
        
        to_email = data['to']
        subject = data['subject']
        html = data['html']
        
        # Send email using domain-level permissions
        response = email_service.send_email_from_user(
            from_email=from_email,
            to_email=to_email,
            subject=subject,
            html_content=html
        )
        
        # Check response
        if response.status_code == 202:
            return jsonify({
                'status': 'success',
                'message': 'Email sent successfully',
                'from': from_email,
                'to': to_email,
                'timestamp': datetime.now().isoformat()
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to send email',
                'details': response.text,
                'status_code': response.status_code
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Internal server error: {str(e)}'
        }), 500

@app.route('/send-email/test', methods=['GET'])
def test_email():
    """Test endpoint to send a sample email"""
    try:
        test_data = {
            "from": "support",  # Will be mapped to support email
            "to": "manpreet.xalt@gmail.com",
            "subject": "Test email with domain authentication",
            "html": """<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Welcome to digiad!</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background: linear-gradient(135deg, #4285f4 0%, #00bcd4 100%);
      margin: 0;
      padding: 20px;
      color: #333;
      min-height: 100vh;
    }

    .email-container {
      max-width: 600px;
      margin: auto;
      background-color: #ffffff;
      border-radius: 8px;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
      padding: 30px;
    }

    .header {
      text-align: center;
      background: linear-gradient(135deg, #4285f4 0%, #00bcd4 100%);
      margin: -30px -30px 30px -30px;
      padding: 25px 30px;
      border-radius: 8px 8px 0 0;
    }

    .header h2 {
      color: #ffffff;
      margin: 0;
      font-size: 28px;
      font-weight: 600;
    }

    .content {
      line-height: 1.8;
      text-align: center;
    }

    .content p {
      margin: 0 0 16px 0;
    }

    .content ul {
      margin: 16px 0;
      padding: 0;
      list-style: none;
      text-align: center;
    }

    .content li {
      margin-bottom: 12px;
      padding: 12px 20px;
      background-color: #f8f9fa;
      border-radius: 6px;
      border-left: 4px solid #4285f4;
      position: relative;
    }

    .content li::before {
      content: "✓";
      color: #4285f4;
      font-weight: bold;
      font-size: 16px;
      margin-right: 8px;
    }

    .button-container {
      text-align: center;
      margin: 30px 0;
    }

    .activation-button {
      display: inline-block;
      padding: 15px 32px;
      background: linear-gradient(135deg, #4285f4 0%, #00bcd4 100%);
      color: #ffffff !important;
      text-decoration: none;
      border-radius: 6px;
      font-weight: 600;
      font-size: 16px;
      letter-spacing: 0.5px;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .activation-button:hover {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(66, 133, 244, 0.3);
    }

    .footer {
      border-top: 1px solid #e0e0e0;
      margin-top: 30px;
      padding-top: 20px;
      text-align: center;
      font-size: 14px;
      color: #888;
    }

    .footer a {
      color: #4285f4;
      text-decoration: none;
    }
  </style>
</head>

<body>
  <div class="email-container">
    <div class="header">
      <h2>Welcome to digiad!</h2>
    </div>
    <div class="content">
      <p>Hi Manpreet</p>
      <p>Welcome to <strong>digiad</strong> – we're excited to have you on board!</p>
      <p>To get started, please activate your account by clicking the button below:</p>
      <div class="button-container">
        <a href="{{activationLink}}" class="activation-button">Activate Your Account</a>
      </div>
      <p>Once your account is activated, you can:</p>
      <ul>
        <li>Create & launch smart ad campaigns across platforms</li>
        <li>Access AI-powered content generation tools</li>
        <li>Track real-time campaign performance and optimization</li>
      </ul>
      <p>If you didn't sign up for digiad, you can safely ignore this email.</p>
      <p>If you need help, contact us at <a href="{{supportMail}}/contact">Contact Support</a></p>
    </div>
    <div class="footer">
      <p>Thanks,<br />The digiad Team</p>
      <p><a href="{{supportMail}}">{{supportMail}}</a></p>
    </div>
  </div>
</body>

</html>"""
        }
        
        with app.test_request_context('/send-email', method='POST', json=test_data):
            return send_email()
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Test failed: {str(e)}'
        }), 500

@app.route('/mailbox-info/<user_type>')
def get_mailbox_info(user_type):
    """Get mailbox information for sales or support"""
    try:
        if user_type.lower() == 'sales':
            user_email = config.SALES_EMAIL
        elif user_type.lower() == 'support':
            user_email = config.SUPPORT_EMAIL
        else:
            return jsonify({
                'status': 'error',
                'message': 'Invalid user type. Use "sales" or "support"'
            }), 400
        
        response = email_service.get_user_mailbox_info(user_email)
        
        if response.status_code == 200:
            return jsonify({
                'status': 'success',
                'data': response.json()
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to get mailbox info',
                'details': response.text
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=3000, debug=True)