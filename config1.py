# config.py
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "any_secret_key")
    CLIENT_ID = os.getenv("CLIENT_ID")
    CLIENT_SECRET = os.getenv("CLIENT_SECRET")
    TENANT_ID = os.getenv("TENANT_ID")  # Use your specific tenant ID, not 'common'
    PORT = int(os.getenv("PORT", 5000))
    
    # For application permissions, use tenant-specific authority
    AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
    GRAPH_ENDPOINT = "https://graph.microsoft.com/v1.0"
    
    # Application permissions scope
    APP_SCOPES = ["https://graph.microsoft.com/.default"]
    
    # Domain email addresses
    SALES_EMAIL = "support@digiad.ai"
    SUPPORT_EMAIL = "sales@digiad.ai"
    
    # Single app token storage
    # APP_ACCESS_TOKEN = os.getenv("app_access_token")
    # APP_EXPIRES_AT = os.getenv("app_expires_at")

    @property
    def APP_ACCESS_TOKEN(self):
        # Read from in-memory env (updated by update_env())
        return os.getenv("app_access_token")
 
    @property
    def APP_EXPIRES_AT(self):
        # Read from in-memory env (and reload from file to be extra safe)
        load_dotenv(override=True)  # ensures latest .env changes from disk are read
        return os.getenv("app_expires_at")
