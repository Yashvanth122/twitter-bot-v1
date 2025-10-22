#!/usr/bin/env python3
"""
Test OAuth Token Exchange with Debugging
"""

import os
import requests
import base64
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_token_exchange():
    """Test token exchange with detailed debugging"""
    
    client_id = os.getenv('CLIENT_ID')
    client_secret = os.getenv('CLIENT_SECRET')
    redirect_uri = os.getenv('REDIRECT_URI')
    
    print("🔍 OAuth Configuration:")
    print(f"Client ID: {client_id}")
    print(f"Client Secret: {client_secret[:10]}...")
    print(f"Redirect URI: {redirect_uri}")
    
    # Test with a simple authorization code
    test_code = "RVd1N2c5emNKcnJtQ3djYU81UFQtSFZvMG1MNmtFMUloQ09Cakx0T1h2VUx1OjE3NjEwMTQ2MTAzODk6MToxOmFjOjE"
    
    url = 'https://api.x.com/2/oauth2/token'
    
    # Create Basic Auth header
    credentials = f"{client_id}:{client_secret}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    # Try different code verifiers
    code_verifiers = [
        '2Kv8pkwn3dp9rFusbGOQTIXCcS1kfw19CejtxAXsjIE',  # Latest
        'wFg6xGQlO6J2QItHh6NDXt9oKtAnzKh-MD3pmHx1FNM',  # Previous
        'challenge'  # Simple test
    ]
    
    for i, code_verifier in enumerate(code_verifiers):
        print(f"\n🧪 Test {i+1}: Code Verifier = {code_verifier[:20]}...")
        
        data = {
            'code': test_code,
            'grant_type': 'authorization_code',
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'code_verifier': code_verifier
        }
        
        try:
            response = requests.post(url, headers=headers, data=data)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                print("✅ SUCCESS!")
                token_data = response.json()
                print(f"Access Token: {token_data.get('access_token', '')[:20]}...")
                return True
            else:
                print(f"❌ Failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    print("🤖 OAuth Token Exchange Test")
    print("=" * 40)
    
    success = test_token_exchange()
    
    if not success:
        print("\n💡 Suggestions:")
        print("1. The authorization code may have expired")
        print("2. Try generating a fresh authorization URL")
        print("3. Make sure you're using the correct bot account")
        print("4. Check if the redirect URI matches exactly")
