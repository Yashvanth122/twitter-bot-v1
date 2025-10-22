#!/usr/bin/env python3
"""
Startup validation for production deployment
Ensures all required environment variables and configurations are present
"""

import os
import sys
from dotenv import load_dotenv

def validate_environment():
    """Validate that all required environment variables are present"""
    print("🔍 Validating environment configuration...")
    
    # Load environment variables
    load_dotenv()
    
    required_vars = [
        'CLIENT_ID',
        'CLIENT_SECRET', 
        'REDIRECT_URI',
        'USER_ACCESS_TOKEN'
    ]
    
    # REFRESH_TOKEN is optional (Twitter doesn't always provide it)
    optional_vars = ['REFRESH_TOKEN']
    
    missing_vars = []
    
    # Check required variables
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
            print(f"❌ Missing required environment variable: {var}")
        else:
            print(f"✅ {var}: {'*' * min(len(value), 20)}...")
    
    # Check optional variables
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {'*' * min(len(value), 20)}...")
        else:
            print(f"⚠️ Optional variable not set: {var} (Twitter may not provide refresh tokens)")
    
    if missing_vars:
        print(f"\n❌ Missing {len(missing_vars)} required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 To fix this:")
        print("   1. Run: python run_oauth.py")
        print("   2. Complete the OAuth flow")
        print("   3. Or manually add the missing variables to your .env file")
        return False
    
    print("\n✅ All required environment variables are present!")
    return True

def validate_token_file():
    """Check if token file exists and is readable"""
    token_file = 'tokens.json'
    if os.path.exists(token_file):
        try:
            import json
            with open(token_file, 'r') as f:
                tokens = json.load(f)
            print(f"✅ Token file exists and is readable")
            return True
        except Exception as e:
            print(f"❌ Token file exists but is corrupted: {e}")
            return False
    else:
        print("⚠️ Token file doesn't exist - will initialize from environment variables")
        return True

def validate_dependencies():
    """Check if all required Python packages are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask',
        'requests',
        'python-dotenv',
        'requests-oauthlib'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'python-dotenv':
                import dotenv
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package}")
    
    if missing_packages:
        print(f"\n❌ Missing {len(missing_packages)} required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 To fix this:")
        print("   pip install " + " ".join(missing_packages))
        return False
    
    print("✅ All required packages are installed!")
    return True

def main():
    """Run all validation checks"""
    print("🚀 Twitter Bot Production Validation")
    print("=" * 50)
    
    checks = [
        validate_dependencies(),
        validate_environment(),
        validate_token_file()
    ]
    
    if all(checks):
        print("\n🎉 All validation checks passed!")
        print("✅ Ready for production deployment!")
        return True
    else:
        print("\n❌ Validation failed!")
        print("❌ Not ready for production deployment")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
