#!/usr/bin/env python3
"""
Exchange Authorization Code for Access Tokens
"""

import os
import requests
import base64
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def exchange_code_for_tokens(authorization_code):
    """Exchange authorization code for access tokens"""
    
    client_id = os.getenv('CLIENT_ID')
    client_secret = os.getenv('CLIENT_SECRET')
    redirect_uri = os.getenv('REDIRECT_URI', 'http://localhost:8080/callback')
    
    if not client_id or not client_secret:
        print("❌ Missing CLIENT_ID or CLIENT_SECRET in .env file")
        return False
    
    url = 'https://api.x.com/2/oauth2/token'
    
    # Create Basic Auth header
    credentials = f"{client_id}:{client_secret}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    data = {
        'code': authorization_code,
        'grant_type': 'authorization_code',
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'code_verifier': '2Kv8pkwn3dp9rFusbGOQTIXCcS1kfw19CejtxAXsjIE'  # Fresh code verifier
    }
    
    try:
        print("🔄 Exchanging authorization code for tokens...")
        response = requests.post(url, headers=headers, data=data)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            token_data = response.json()
            
            # Save tokens to .env file
            save_tokens_to_env(token_data)
            
            print("✅ Successfully obtained and saved tokens!")
            print(f"Access Token: {token_data.get('access_token', '')[:20]}...")
            print(f"Refresh Token: {token_data.get('refresh_token', '')[:20]}...")
            print(f"Token Type: {token_data.get('token_type', '')}")
            print(f"Expires In: {token_data.get('expires_in', '')} seconds")
            
            return True
        else:
            print(f"❌ Token exchange failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Token exchange error: {e}")
        return False

def save_tokens_to_env(token_data):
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
            updated_lines.append(f'REFRESH_TOKEN={token_data["refresh_token"]}\n')
            refresh_token_updated = True
        else:
            updated_lines.append(line)
    
    # Add tokens if they weren't found
    if not user_token_updated:
        updated_lines.append(f'USER_ACCESS_TOKEN={token_data["access_token"]}\n')
    if not refresh_token_updated:
        updated_lines.append(f'REFRESH_TOKEN={token_data["refresh_token"]}\n')
    
    # Write back to .env file
    try:
        with open(env_file, 'w') as f:
            f.writelines(updated_lines)
        print("✅ Tokens saved to .env file")
    except Exception as e:
        print(f"❌ Failed to save tokens: {e}")

if __name__ == "__main__":
    # The authorization code you received
    auth_code = "V3FHRkYyLVBNLTZTUmttRmU4VzZWQWFLQmdMdGtKRGk1NHF2UFRLazJWVEh5OjE3NjEwMTQ0Nzc1Mjk6MToxOmFjOjE"
    
    print("🤖 Twitter Bot Token Exchange")
    print("=" * 40)
    
    success = exchange_code_for_tokens(auth_code)
    
    if success:
        print("\n🎉 Authentication complete!")
        print("Your bot is now authenticated with the correct account.")
        print("You can now post replies from your bot account.")
    else:
        print("\n❌ Authentication failed.")
        print("Please check your credentials and try again.")
