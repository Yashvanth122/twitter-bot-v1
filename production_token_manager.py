"""
Production Token Manager for Twitter Bot
Handles token refresh and fallback strategies for production deployment
"""

import os
import json
import requests
import base64
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class ProductionTokenManager:
    """
    Production-ready token manager with multiple fallback strategies
    """
    
    def __init__(self):
        self.client_id = os.getenv('CLIENT_ID')
        self.client_secret = os.getenv('CLIENT_SECRET')
        self.redirect_uri = os.getenv('REDIRECT_URI')
        
        # Load tokens
        self.access_token = os.getenv('USER_ACCESS_TOKEN')
        self.refresh_token = os.getenv('REFRESH_TOKEN')
        
        # Token expiration tracking
        self.token_expires_at = None
        self.refresh_threshold_minutes = 5  # Refresh 5 minutes before expiry
        
        # Load token expiration from file if available
        self.load_token_expiration()
    
    def load_token_expiration(self):
        """Load token expiration from tokens.json if available"""
        try:
            if os.path.exists('tokens.json'):
                with open('tokens.json', 'r') as f:
                    token_data = json.load(f)
                    if 'expires_at' in token_data:
                        self.token_expires_at = datetime.fromisoformat(token_data['expires_at'])
                        logger.info(f"✅ Loaded token expiration: {self.token_expires_at}")
        except Exception as e:
            logger.warning(f"⚠️ Could not load token expiration: {e}")
    
    def get_valid_access_token(self) -> Optional[str]:
        """
        Get a valid access token, refreshing if necessary
        Returns None if no valid token can be obtained
        """
        if not self.access_token:
            logger.error("❌ No access token available")
            return None
        
        # Check if token needs refresh
        if self.needs_refresh():
            logger.info("🔄 Token needs refresh, attempting...")
            if not self.refresh_access_token():
                logger.warning("⚠️ Token refresh failed, using existing token")
                # In production, we might want to implement additional fallback strategies
        
        return self.access_token
    
    def needs_refresh(self) -> bool:
        """Check if token needs refresh"""
        if not self.token_expires_at:
            # If we don't know expiration, assume it needs refresh
            return True
        
        now = datetime.now()
        time_until_expiry = self.token_expires_at - now
        minutes_until_expiry = time_until_expiry.total_seconds() / 60
        
        return minutes_until_expiry <= self.refresh_threshold_minutes
    
    def refresh_access_token(self) -> bool:
        """Refresh access token using refresh token"""
        if not self.refresh_token:
            logger.error("❌ No refresh token available")
            return False
        
        if not self.client_id or not self.client_secret:
            logger.error("❌ Missing client credentials")
            return False
        
        url = "https://api.x.com/2/oauth2/token"
        
        # Create Basic Auth header
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token
        }
        
        try:
            logger.info("🔄 Attempting to refresh access token...")
            response = requests.post(url, headers=headers, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                
                # Update tokens
                self.access_token = token_data['access_token']
                if 'refresh_token' in token_data:
                    self.refresh_token = token_data['refresh_token']
                
                # Calculate expiration
                expires_in = token_data.get('expires_in', 7200)  # Default 2 hours
                self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
                
                # Save to file
                self.save_tokens_to_file()
                
                # Update .env file
                self.update_env_file()
                
                logger.info(f"✅ Token refreshed successfully, expires at: {self.token_expires_at}")
                return True
            else:
                logger.error(f"❌ Token refresh failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Token refresh error: {e}")
            return False
    
    def save_tokens_to_file(self):
        """Save tokens to tokens.json file"""
        try:
            token_data = {
                'access_token': self.access_token,
                'refresh_token': self.refresh_token,
                'expires_at': self.token_expires_at.isoformat() if self.token_expires_at else None,
                'updated_at': datetime.now().isoformat()
            }
            
            with open('tokens.json', 'w') as f:
                json.dump(token_data, f, indent=2)
            
            logger.info("✅ Tokens saved to file")
        except Exception as e:
            logger.error(f"❌ Error saving tokens: {e}")
    
    def update_env_file(self):
        """Update .env file with new tokens"""
        try:
            env_file = '.env'
            if not os.path.exists(env_file):
                logger.warning("⚠️ .env file not found")
                return
            
            # Read current .env file
            with open(env_file, 'r') as f:
                lines = f.readlines()
            
            # Update token lines
            updated_lines = []
            for line in lines:
                if line.startswith('USER_ACCESS_TOKEN='):
                    updated_lines.append(f'USER_ACCESS_TOKEN={self.access_token}\n')
                elif line.startswith('REFRESH_TOKEN='):
                    updated_lines.append(f'REFRESH_TOKEN={self.refresh_token}\n')
                else:
                    updated_lines.append(line)
            
            # Write updated .env file
            with open(env_file, 'w') as f:
                f.writelines(updated_lines)
            
            logger.info("✅ .env file updated with new tokens")
        except Exception as e:
            logger.error(f"❌ Error updating .env file: {e}")
    
    def get_token_status(self) -> Dict:
        """Get current token status"""
        if not self.access_token:
            return {
                'status': 'missing',
                'message': 'No access token available',
                'expires_at': None,
                'minutes_until_expiry': None
            }
        
        if not self.token_expires_at:
            return {
                'status': 'unknown',
                'message': 'Token expiration unknown',
                'expires_at': None,
                'minutes_until_expiry': None
            }
        
        now = datetime.now()
        time_until_expiry = self.token_expires_at - now
        minutes_until_expiry = time_until_expiry.total_seconds() / 60
        
        if minutes_until_expiry <= 0:
            status = 'expired'
            message = 'Token has expired'
        elif minutes_until_expiry <= self.refresh_threshold_minutes:
            status = 'expiring_soon'
            message = f'Token expires in {minutes_until_expiry:.1f} minutes'
        else:
            status = 'valid'
            message = f'Token valid for {minutes_until_expiry:.1f} minutes'
        
        return {
            'status': status,
            'message': message,
            'expires_at': self.token_expires_at.isoformat(),
            'minutes_until_expiry': minutes_until_expiry
        }
    
    def needs_oauth_setup(self) -> bool:
        """Check if OAuth setup is needed"""
        return not self.access_token or not self.client_id or not self.client_secret
