import os
import requests
import base64
from dotenv import load_dotenv
from token_manager import TokenManager

# Load environment variables
load_dotenv()

class TwitterAuth:
    def __init__(self):
        self.app_bearer_token = os.getenv('APP_BEARER_TOKEN')
        self.client_id = os.getenv('CLIENT_ID')
        self.client_secret = os.getenv('CLIENT_SECRET')
        self.redirect_uri = os.getenv('REDIRECT_URI')
        
        # Initialize token manager for automatic refresh
        self.token_manager = TokenManager()
    
    def get_app_headers(self):
        """Get headers for app-only bearer token requests (read operations)"""
        if not self.app_bearer_token:
            raise ValueError("APP_BEARER_TOKEN not found in environment variables")
        
        return {
            "Authorization": f"Bearer {self.app_bearer_token}",
            "Content-Type": "application/json"
        }
    
    def get_user_headers(self):
        """Get headers for user context requests (write operations) with automatic token refresh"""
        # Get valid access token (automatically refreshes if needed)
        access_token = self.token_manager.get_valid_access_token()
        
        if not access_token:
            raise ValueError("Unable to get valid access token")
        
        return {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    
    def refresh_access_token(self):
        """Refresh the user access token using the refresh token"""
        return self.token_manager.refresh_access_token()
    
    def get_token_status(self):
        """Get current token status for monitoring"""
        return self.token_manager.get_token_status()
    
    
    def validate_credentials(self):
        """Validate that required credentials are present"""
        missing = []
        
        if not self.app_bearer_token:
            missing.append("APP_BEARER_TOKEN")
        if not self.client_id:
            missing.append("CLIENT_ID")
        if not self.client_secret:
            missing.append("CLIENT_SECRET")
        if not self.redirect_uri:
            missing.append("REDIRECT_URI")
        
        if missing:
            raise ValueError(f"Missing required credentials: {', '.join(missing)}")
        
        return True
