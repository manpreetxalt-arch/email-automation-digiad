# email_service.py
import requests
import json
from datetime import datetime
from auth3 import DomainAuthService
from config1 import Config

class DomainEmailService:
    def __init__(self):
        self.auth_service = DomainAuthService()
        self.config = Config()
    
    def send_email_from_user(self, from_email, to_email, subject, html_content):
        """Send email on behalf of a specific user using application permissions"""
        
        # Get valid app access token
        access_token = self.auth_service.get_valid_access_token()
        if not access_token:
            raise Exception("Failed to get valid access token")
        
        # Prepare email payload
        email_payload = {
            "message": {
                "subject": subject,
                "body": {
                    "contentType": "HTML",
                    "content": html_content
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": to_email
                        }
                    }
                ]
            }
        }
        
        # Send email on behalf of the specific user
        graph_url = f"https://graph.microsoft.com/v1.0/users/{from_email}/sendMail"
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            graph_url,
            headers=headers,
            data=json.dumps(email_payload)
        )
        
        return response
    
    def get_user_mailbox_info(self, user_email):
        """Get mailbox information for a specific user"""
        access_token = self.auth_service.get_valid_access_token()
        if not access_token:
            raise Exception("Failed to get valid access token")
        
        graph_url = f"https://graph.microsoft.com/v1.0/users/{user_email}"
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(graph_url, headers=headers)
        return response
    
