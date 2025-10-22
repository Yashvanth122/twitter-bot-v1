#!/usr/bin/env python3
"""
Run OAuth setup with correct redirect URI for bot account
"""

import os
from oauth_setup import OAuthSetup

# Set the redirect URI to port 5004 to avoid conflicts
os.environ['REDIRECT_URI'] = 'http://localhost:5004/callback'

# Create and run OAuth setup
oauth = OAuthSetup()
oauth.run_setup(port=5004)
