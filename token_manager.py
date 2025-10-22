#!/usr/bin/env python3
"""
Token Manager - Proactive Token Refresh System
Handles automatic refresh of USER_ACCESS_TOKEN before expiration
"""

import os
import json
import requests
import base64
from datetime import datetime, timedelta
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TokenManager:
    def __init__(self):
        self.client_id = os.getenv('CLIENT_ID')
        self.client_secret = os.getenv('CLIENT_SECRET')
        self.refresh_token = os.getenv('REFRESH_TOKEN')
        
        # Token storage file
        self.token_file = 'tokens.json'
        
        # Load existing tokens or initialize
        self.tokens = self.load_tokens()
        
        # Refresh threshold (refresh 5 minutes before expiration)
        self.refresh_threshold_minutes = 5
        
    def load_tokens(self):
        """Load tokens from file or environment variables"""
        try:
            if os.path.exists(self.token_file):
                with open(self.token_file, 'r') as f:
                    tokens = json.load(f)
                    logger.info("✅ Loaded tokens from file")
                    return tokens
            else:
                # Initialize from environment variables (if they exist)
                access_token = os.getenv('USER_ACCESS_TOKEN')
                refresh_token = os.getenv('REFRESH_TOKEN')
                
                if access_token:
                    tokens = {
                        'access_token': access_token,
                        'refresh_token': refresh_token,  # Can be None
                        'expires_at': None,  # Will be set after first refresh
                        'token_type': 'bearer',
                        'scope': 'tweet.read tweet.write'
                    }
                    logger.info("✅ Initialized tokens from environment")
                    return tokens
                else:
                    logger.warning("⚠️ No tokens found - OAuth setup required")
                    return {}
        except Exception as e:
            logger.error(f"❌ Failed to load tokens: {e}")
            return {}
    
    def save_tokens(self):
        """Save tokens to file"""
        try:
            with open(self.token_file, 'w') as f:
                json.dump(self.tokens, f, indent=2)
            logger.info("✅ Tokens saved to file")
        except Exception as e:
            logger.error(f"❌ Failed to save tokens: {e}")
    
    def get_valid_access_token(self):
        """Get a valid access token, refreshing if necessary"""
        if self.is_access_token_expired():
            logger.info("🔄 Access token expired or expiring soon, refreshing...")
            if self.refresh_access_token():
                return self.tokens['access_token']
            else:
                logger.error("❌ Failed to refresh access token")
                return None
        return self.tokens['access_token']
    
    def is_access_token_expired(self):
        """Check if access token is expired or will expire soon"""
        if not self.tokens.get('access_token'):
            logger.warning("⚠️ No access token found")
            return True
            
        if not self.tokens.get('expires_at'):
            logger.warning("⚠️ No expiration time found, assuming valid for now")
            return False
        
        try:
            expires_at = datetime.fromisoformat(self.tokens['expires_at'])
            now = datetime.now()
            
            # Check if token expires within threshold
            time_until_expiry = expires_at - now
            minutes_until_expiry = time_until_expiry.total_seconds() / 60
            
            if minutes_until_expiry <= self.refresh_threshold_minutes:
                logger.info(f"🔄 Token expires in {minutes_until_expiry:.1f} minutes, refreshing...")
                return True
                
            logger.info(f"✅ Token valid for {minutes_until_expiry:.1f} more minutes")
            return False
            
        except Exception as e:
            logger.error(f"❌ Error checking token expiration: {e}")
            return True
    
    def refresh_access_token(self):
        """Refresh the access token using the refresh token"""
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
                self.tokens['access_token'] = token_data.get('access_token')
                self.tokens['refresh_token'] = token_data.get('refresh_token', self.refresh_token)
                self.tokens['token_type'] = token_data.get('token_type', 'bearer')
                self.tokens['scope'] = token_data.get('scope', 'tweet.read tweet.write')
                
                # Calculate expiration time (typically 2 hours from now)
                expires_in = token_data.get('expires_in', 7200)  # Default 2 hours
                expires_at = datetime.now() + timedelta(seconds=expires_in)
                self.tokens['expires_at'] = expires_at.isoformat()
                
                # Update refresh token for next use
                self.refresh_token = self.tokens['refresh_token']
                
                # Save tokens
                self.save_tokens()
                
                # Update environment variables
                self.update_env_file()
                
                logger.info("✅ Successfully refreshed access token")
                logger.info(f"📅 Token expires at: {expires_at}")
                return True
                
            else:
                logger.error(f"❌ Token refresh failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Token refresh error: {e}")
            return False
    
    def update_env_file(self):
        """Update the .env file with new tokens"""
        env_file = '.env'
        
        # Read current .env file
        env_lines = []
        if os.path.exists(env_file):
            with open(env_file, 'r') as f:
                env_lines = f.readlines()
        
        # Update or add tokens
        updated_lines = []
        user_token_updated = False
        refresh_token_updated = False
        
        for line in env_lines:
            if line.startswith('USER_ACCESS_TOKEN='):
                updated_lines.append(f'USER_ACCESS_TOKEN={self.tokens["access_token"]}\n')
                user_token_updated = True
            elif line.startswith('REFRESH_TOKEN='):
                updated_lines.append(f'REFRESH_TOKEN={self.tokens["refresh_token"]}\n')
                refresh_token_updated = True
            else:
                updated_lines.append(line)
        
        # Add tokens if they weren't found
        if not user_token_updated:
            updated_lines.append(f'USER_ACCESS_TOKEN={self.tokens["access_token"]}\n')
        if not refresh_token_updated:
            updated_lines.append(f'REFRESH_TOKEN={self.tokens["refresh_token"]}\n')
        
        # Write back to .env file
        try:
            with open(env_file, 'w') as f:
                f.writelines(updated_lines)
            logger.info("✅ Updated .env file with new tokens")
        except Exception as e:
            logger.error(f"❌ Failed to update .env file: {e}")
    
    def needs_oauth_setup(self):
        """Check if OAuth setup is needed"""
        return not self.tokens or not self.tokens.get('access_token')
    
    def get_token_status(self):
        """Get current token status for monitoring"""
        if not self.tokens.get('access_token'):
            return {
                'status': 'no_token',
                'message': 'No access token available',
                'expires_at': None,
                'minutes_until_expiry': None
            }
        
        if not self.tokens.get('expires_at'):
            return {
                'status': 'unknown_expiry',
                'message': 'Token available but expiration unknown',
                'expires_at': None,
                'minutes_until_expiry': None
            }
        
        try:
            expires_at = datetime.fromisoformat(self.tokens['expires_at'])
            now = datetime.now()
            time_until_expiry = expires_at - now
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
                'expires_at': self.tokens['expires_at'],
                'minutes_until_expiry': minutes_until_expiry
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error checking token status: {e}',
                'expires_at': self.tokens.get('expires_at'),
                'minutes_until_expiry': None
            }
    
    def validate_credentials(self):
        """Validate that required credentials are present"""
        missing = []
        
        if not self.client_id:
            missing.append("CLIENT_ID")
        if not self.client_secret:
            missing.append("CLIENT_SECRET")
        if not self.refresh_token:
            missing.append("REFRESH_TOKEN")
        
        if missing:
            logger.error(f"❌ Missing required credentials: {', '.join(missing)}")
            return False
        
        logger.info("✅ All required credentials present")
        return True

# Test the TokenManager
if __name__ == "__main__":
    token_manager = TokenManager()
    
    if token_manager.validate_credentials():
        print("🔍 Token Status:")
        status = token_manager.get_token_status()
        print(f"Status: {status['status']}")
        print(f"Message: {status['message']}")
        print(f"Expires at: {status['expires_at']}")
        print(f"Minutes until expiry: {status['minutes_until_expiry']}")
        
        print("\n🔄 Getting valid access token...")
        valid_token = token_manager.get_valid_access_token()
        if valid_token:
            print("✅ Got valid access token")
        else:
            print("❌ Failed to get valid access token")
    else:
        print("❌ Missing required credentials")
