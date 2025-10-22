#!/usr/bin/env python3
"""
Generate OAuth Authorization URL for Bot Account
"""

import os
import secrets
import hashlib
import base64
import urllib.parse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_authorization_url():
    """Generate OAuth authorization URL"""
    
    client_id = os.getenv('CLIENT_ID')
    redirect_uri = os.getenv('REDIRECT_URI', 'http://localhost:8080/callback')
    
    if not client_id:
        print("❌ Missing CLIENT_ID in .env file")
        return None
    
    # Generate PKCE parameters
    code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode('utf-8')).digest()).decode('utf-8').rstrip('=')
    
    # Generate state for security
    state = secrets.token_urlsafe(32)
    
    params = {
        'response_type': 'code',
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'scope': 'tweet.read tweet.write users.read',
        'state': state,
        'code_challenge': code_challenge,
        'code_challenge_method': 'S256'
    }
    
    base_url = 'https://twitter.com/i/oauth2/authorize'
    query_string = urllib.parse.urlencode(params)
    auth_url = f"{base_url}?{query_string}"
    
    print("🤖 Twitter Bot OAuth Authorization")
    print("=" * 50)
    print(f"Client ID: {client_id}")
    print(f"Redirect URI: {redirect_uri}")
    print(f"Code Verifier: {code_verifier}")
    print(f"State: {state}")
    print("\n🔗 Authorization URL:")
    print(auth_url)
    print("\n📋 Instructions:")
    print("1. Copy the URL above")
    print("2. Open it in your browser")
    print("3. Login with YOUR BOT ACCOUNT")
    print("4. Authorize the app")
    print("5. Copy the 'code' parameter from the redirect URL")
    print("6. Run: python exchange_code.py <your_code>")
    
    return auth_url, code_verifier, state

if __name__ == "__main__":
    generate_authorization_url()
