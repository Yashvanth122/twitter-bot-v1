#!/usr/bin/env python3
"""
OAuth 2.0 PKCE Setup for Twitter Bot
Complete authentication flow to get user access tokens
"""

import os
import secrets
import hashlib
import base64
import urllib.parse
import webbrowser
from flask import Flask, request, redirect, url_for, render_template_string
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OAuthSetup:
    def __init__(self):
        self.client_id = os.getenv('CLIENT_ID')
        self.client_secret = os.getenv('CLIENT_SECRET')
        self.redirect_uri = os.getenv('REDIRECT_URI', 'http://localhost:5004/callback')
        
        # PKCE parameters
        self.code_verifier = self.generate_code_verifier()
        self.code_challenge = self.generate_code_challenge(self.code_verifier)
        
        # Store state for security
        self.state = secrets.token_urlsafe(32)
        
        # Flask app for OAuth callback
        self.app = Flask(__name__)
        self.setup_routes()
        
    def generate_code_verifier(self):
        """Generate PKCE code verifier"""
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    
    def generate_code_challenge(self, code_verifier):
        """Generate PKCE code challenge"""
        digest = hashlib.sha256(code_verifier.encode('utf-8')).digest()
        return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')
    
    def get_authorization_url(self):
        """Generate OAuth authorization URL"""
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': 'tweet.read tweet.write users.read',
            'state': self.state,
            'code_challenge': self.code_challenge,
            'code_challenge_method': 'S256'
        }
        
        base_url = 'https://twitter.com/i/oauth2/authorize'
        query_string = urllib.parse.urlencode(params)
        return f"{base_url}?{query_string}"
    
    def exchange_code_for_tokens(self, authorization_code):
        """Exchange authorization code for access tokens"""
        url = 'https://api.x.com/2/oauth2/token'
        
        # Create Basic Auth header
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        data = {
            'code': authorization_code,
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'code_verifier': self.code_verifier
        }
        
        try:
            import requests
            response = requests.post(url, headers=headers, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                logger.info("✅ Successfully obtained tokens")
                logger.info(f"📋 Token response keys: {list(token_data.keys())}")
                return token_data
            else:
                logger.error(f"❌ Token exchange failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Token exchange error: {e}")
            return None
    
    def save_tokens_to_env(self, token_data):
        """Save tokens to .env file"""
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
                updated_lines.append(f'USER_ACCESS_TOKEN={token_data["access_token"]}\n')
                user_token_updated = True
            elif line.startswith('REFRESH_TOKEN='):
                # Only update refresh token if it exists in the response
                if "refresh_token" in token_data:
                    updated_lines.append(f'REFRESH_TOKEN={token_data["refresh_token"]}\n')
                else:
                    updated_lines.append(line)  # Keep existing refresh token
                refresh_token_updated = True
            else:
                updated_lines.append(line)
        
        # Add tokens if they weren't found
        if not user_token_updated:
            updated_lines.append(f'USER_ACCESS_TOKEN={token_data["access_token"]}\n')
        if not refresh_token_updated and "refresh_token" in token_data:
            updated_lines.append(f'REFRESH_TOKEN={token_data["refresh_token"]}\n')
        
        # Write back to .env file
        try:
            with open(env_file, 'w') as f:
                f.writelines(updated_lines)
            logger.info("✅ Tokens saved to .env file")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to save tokens: {e}")
            return False
    
    def setup_routes(self):
        """Setup Flask routes for OAuth callback"""
        
        @self.app.route('/')
        def index():
            return render_template_string('''
            <!DOCTYPE html>
            <html>
            <head>
                <title>Twitter Bot OAuth Setup</title>
                <style>
                    body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
                    .button { background: #1da1f2; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 10px 0; }
                    .success { background: #d4edda; color: #155724; padding: 15px; border-radius: 5px; margin: 20px 0; }
                    .error { background: #f8d7da; color: #721c24; padding: 15px; border-radius: 5px; margin: 20px 0; }
                </style>
            </head>
            <body>
                <h1>🤖 Twitter Bot OAuth Setup</h1>
                <p>Click the button below to authenticate your Twitter bot account:</p>
                <a href="/auth" class="button">🔐 Authenticate with Twitter</a>
                <p><strong>Note:</strong> This will open Twitter in your browser. After authentication, you'll be redirected back here.</p>
            </body>
            </html>
            ''')
        
        @self.app.route('/auth')
        def auth():
            auth_url = self.get_authorization_url()
            return redirect(auth_url)
        
        @self.app.route('/callback')
        def callback():
            code = request.args.get('code')
            state = request.args.get('state')
            error = request.args.get('error')
            
            if error:
                return render_template_string('''
                <!DOCTYPE html>
                <html>
                <head><title>OAuth Error</title></head>
                <body>
                    <div class="error">
                        <h2>❌ Authentication Error</h2>
                        <p>Error: {{ error }}</p>
                        <p>Description: {{ request.args.get('error_description', 'Unknown error') }}</p>
                        <a href="/">Try Again</a>
                    </div>
                </body>
                </html>
                ''', error=error)
            
            if not code:
                return render_template_string('''
                <!DOCTYPE html>
                <html>
                <head><title>OAuth Error</title></head>
                <body>
                    <div class="error">
                        <h2>❌ No Authorization Code</h2>
                        <p>Twitter did not provide an authorization code.</p>
                        <a href="/">Try Again</a>
                    </div>
                </body>
                </html>
                ''')
            
            if state != self.state:
                return render_template_string('''
                <!DOCTYPE html>
                <html>
                <head><title>OAuth Error</title></head>
                <body>
                    <div class="error">
                        <h2>❌ Invalid State</h2>
                        <p>Security validation failed. Please try again.</p>
                        <a href="/">Try Again</a>
                    </div>
                </body>
                </html>
                ''')
            
            # Exchange code for tokens
            token_data = self.exchange_code_for_tokens(code)
            
            if token_data:
                # Save tokens to .env
                if self.save_tokens_to_env(token_data):
                    return render_template_string('''
                    <!DOCTYPE html>
                    <html>
                    <head><title>OAuth Success</title></head>
                    <body>
                        <div class="success">
                            <h2>✅ Authentication Successful!</h2>
                            <p>Your Twitter bot has been successfully authenticated.</p>
                            <p><strong>Access Token:</strong> {{ token_data.access_token[:20] }}...</p>
                            {% if token_data.refresh_token %}
                            <p><strong>Refresh Token:</strong> {{ token_data.refresh_token[:20] }}...</p>
                            {% else %}
                            <p><strong>Refresh Token:</strong> Not provided by Twitter</p>
                            {% endif %}
                            <p><strong>Token Type:</strong> {{ token_data.token_type }}</p>
                            <p><strong>Expires In:</strong> {{ token_data.expires_in }} seconds</p>
                            <p>You can now close this window and use your Twitter bot!</p>
                        </div>
                    </body>
                    </html>
                    ''', token_data=token_data)
                else:
                    return render_template_string('''
                    <!DOCTYPE html>
                    <html>
                    <head><title>OAuth Error</title></head>
                    <body>
                        <div class="error">
                            <h2>❌ Token Save Failed</h2>
                            <p>Authentication succeeded but failed to save tokens to .env file.</p>
                            <p>Please check file permissions and try again.</p>
                            <a href="/">Try Again</a>
                        </div>
                    </body>
                    </html>
                    ''')
            else:
                return render_template_string('''
                <!DOCTYPE html>
                <html>
                <head><title>OAuth Error</title></head>
                <body>
                    <div class="error">
                        <h2>❌ Token Exchange Failed</h2>
                        <p>Failed to exchange authorization code for tokens.</p>
                        <p>Please check your credentials and try again.</p>
                        <a href="/">Try Again</a>
                    </div>
                </body>
                </html>
                ''')
    
    def run_setup(self, port=5004):
        """Run the OAuth setup server"""
        logger.info("🚀 Starting OAuth setup server...")
        logger.info(f"📱 Open your browser to: http://localhost:{port}")
        logger.info("🔐 Follow the authentication flow to get your tokens")
        
        self.app.run(host='0.0.0.0', port=port, debug=True)

def main():
    """Main function to run OAuth setup"""
    print("🤖 Twitter Bot OAuth Setup")
    print("=" * 40)
    
    # Check required environment variables
    required_vars = ['CLIENT_ID', 'CLIENT_SECRET']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please add them to your .env file:")
        for var in missing_vars:
            print(f"  {var}=your_value_here")
        return
    
    # Create OAuth setup instance
    oauth_setup = OAuthSetup()
    
    # Run the setup server
    oauth_setup.run_setup()

if __name__ == "__main__":
    main()
