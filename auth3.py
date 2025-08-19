

# auth_service.py
import requests
import json
from datetime import datetime, timedelta
from config1 import Config
import os

class DomainAuthService:
    def __init__(self):
        self.config = Config()
    
    def get_app_access_token(self):
        """Get application. access token using client credentials flow"""
        token_url = f"{self.config.AUTHORITY}/oauth2/v2.0/token"
        
        data = {
            'client_id': self.config.CLIENT_ID,
            'client_secret': self.config.CLIENT_SECRET,
            'scope': ' '.join(self.config.APP_SCOPES),
            'grant_type': 'client_credentials'
        }
        
        response = requests.post(token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            
            # Calculate expiry time
            expires_at = datetime.now() + timedelta(seconds=token_data['expires_in'])
            token_data['expires_at'] = expires_at.isoformat()
            
            # Update environment variables
            self.update_env("app_access_token", token_data['access_token'])
            self.update_env("app_expires_at", expires_at.isoformat())
            
            return token_data['access_token']
        else:
            print(f"Failed to get app token: {response.text}")
            return None
    
    def get_valid_access_token(self):
        """Get a valid application access token, refreshing if necessary"""
        try:
            if self.config.APP_EXPIRES_AT:
                expires_at = datetime.fromisoformat(self.config.APP_EXPIRES_AT)
                print(expires_at)
                print(datetime.now() + timedelta(minutes=5))
                if expires_at <= datetime.now() + timedelta(minutes=5):
                    print("App token expired or expiring soon, refreshing...")
                    return self.get_app_access_token()
                else:
                    print("Using existing valid app token")
                    return self.config.APP_ACCESS_TOKEN
            else:
                print("No existing token, getting new one...")
                return self.get_app_access_token()
                
        except Exception as e:
            print(f"Error getting valid access token: {e}")
            return self.get_app_access_token()
    
    def update_env(self, key: str, new_value: str, file_path=".env"):
        """Update environment variable in .env file"""
        updated = False
        new_line = f'{key}={new_value}\n'
        
        # Read existing lines
        try:
            with open(file_path, 'r') as file:
                lines = file.readlines()
        except FileNotFoundError:
            lines = []
        
        # Write updated content
        with open(file_path, 'w') as file:
            for line in lines:
                if line.strip().startswith(f"{key}="):
                    file.write(new_line)
                    updated = True
                else:
                    file.write(line)
            
            # Append if not found
            if not updated:
                file.write(new_line)
        
        # Update runtime environment
        os.environ[key] = new_value