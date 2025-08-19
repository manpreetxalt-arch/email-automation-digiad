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
 
from pybars import Compiler
 
def render_hbs_template(template_name, context):
    """Render  a Handlebars (.hbs) template with the given context dict"""
    compiler = Compiler()
    with open(f"templates/{template_name}", "r", encoding="utf-8") as f:
        source = f.read()
    template = compiler.compile(source)
    return template(context)
 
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
        required_fields = ['from', 'to', 'subject','template']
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
        html = render_hbs_template(data["template"], data.get("context", {}))
       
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
        name = "Ruchi"
        email = "ruchi.jha@xaltanalytics.com"
        email_2 = "ruchi.jha@xaltanalytics.com"
        appName = "Digiad"
        otp = "7894"
        planName = "Pro"
        paymentId = "xyz"
        billingDate = "13 August 2025"
        amount = "Rs 2000"
 
        test_data = {
            "from": "support",  # Will be mapped to support email
            "to": "ruchi.jha@xaltanalytics.com",
            "subject": "Test email with domain authentication",
            "html": f"""<!DOCTYPE html>
            <html lang="en">
 
            <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Subscription Confirmed - {{appName}}</title>
            <style>
                body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #4285f4 0%, #00bcd4 100%);
                color: #333;
                line-height: 1.6;
                margin: 0;
                padding: 20px;
                min-height: 100vh;
                }}
 
                .container {{
                max-width: 600px;
                margin: 0 auto;
                background: #ffffff;
                border-radius: 12px;
                overflow: hidden;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
                }}
 
                .header {{
 
                background: linear-gradient(135deg, #4285f4 0%, #00bcd4 100%);
                color: white;
                text-align: center;
                padding: 40px 20px;
                }}
 
                .header h1 {{
                margin: 0;
                font-size: 32px;
                font-weight: bold;
                }}
 
                .content {{
                padding: 40px 30px;
                text-align: center;
                }}
 
                .greeting {{
                font-size: 18px;
                margin-bottom: 20px;
                color: #333;
                }}
 
                .main-text {{
                font-size: 16px;
                margin-bottom: 30px;
                color: #555;
                }}
 
                .details-paragraph {{
                background-color: #f8f9fa;
                border-left: 4px solid #4285f4;
                padding: 20px;
                margin: 25px 0;
                border-radius: 6px;
                font-size: 16px;
                line-height: 1.8;
                }}
 
                .confirmation-text {{
                font-size: 16px;
                margin: 25px 0;
                color: #555;
                }}
 
                .support-text {{
                font-size: 16px;
                margin-bottom: 30px;
                color: #555;
                }}
 
                .footer {{
 
                background-color: #f8f9fa;
 
                text-align: center;
 
                padding: 30px 20px;
 
                border-top: 1px solid #e9ecef;
 
                }}
 
                .footer-text {{
 
                font-size: 16px;
 
                margin-bottom: 15px;
 
                color: #333;
 
                }}
 
                .footer-link {{
 
                color: #4285f4;
 
                text-decoration: none;
 
                font-size: 14px;
 
                }}
 
                .footer-link:hover {{
 
                text-decoration: underline;
 
                }}
 
                .support-email {{
 
                color: #4285f4;
 
                text-decoration: none;
 
                font-size: 14px;
 
                margin-top: 10px;
 
                display: inline-block;
 
                }}
 
                .copyright {{
 
                margin-top: 20px;
 
                font-size: 12px;
 
                color: #999;
 
                }}
            </style>
            </head>
 
            <body>
            <div class="container">
                <div class="header">
                <h1>Subscription Confirmed</h1>
                </div>
                <div class="content">
                <div class="greeting">Hello {name},</div>
                <div class="main-text">
 
                    We received your subscription request and it has been successfully processed. Your subscription details are as
                    follows:
                </div>
                <div class="details-paragraph">
 
                    Your <strong>{planName}</strong> subscription for <strong>{amount}</strong> has been activated. Your next
                    billing date is <strong>{billingDate}</strong> and your payment ID is <strong>{paymentId}</strong> for your
                    records.
                </div>
                <div class="confirmation-text">
 
                    You now have access to all the premium features included in your plan. We appreciate your support!
                </div>
                <div class="support-text">
 
                    For further assistance, feel free to contact our support team.
                </div>
                </div>
                <div class="footer">
                <div class="footer-text">
                    Thank you,<br>
                    The {appName} Team
                </div>
                {{!-- <a href="{email}/contact" class="footer-link">Contact Support</a> --}}
                <a href="{email}" class="support-email">{email}</a>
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
 