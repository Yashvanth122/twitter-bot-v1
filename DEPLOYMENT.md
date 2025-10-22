# Twitter Bot - Production Deployment Guide

## 🚀 Quick Production Setup

### Prerequisites
- Python 3.8+ 
- Twitter Developer Account with API access
- Server with internet access

### 1. Environment Setup

```bash
# Clone/upload your bot code
cd TwitterBotV1

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install production dependencies
pip install -r requirements-prod.txt
```

### 2. Configuration

```bash
# Copy and edit environment file
cp .env.example .env

# Required environment variables:
CLIENT_ID=your_twitter_client_id
CLIENT_SECRET=your_twitter_client_secret
REDIRECT_URI=http://localhost:5004/callback
USER_ACCESS_TOKEN=your_access_token
REFRESH_TOKEN=your_refresh_token
```

### 3. OAuth Setup (First Time Only)

```bash
# Run OAuth setup to get tokens
python run_oauth.py

# Follow the browser flow to authenticate
# This will automatically save tokens to .env
```

### 4. Validation

```bash
# Validate your setup
python startup_validation.py

# Should show: ✅ Ready for production deployment!
```

### 5. Run Production Server

```bash
# Development mode
python web.py

# Production mode with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 web:app
```

## 🔧 Core Functionality Verification

### Test Search
- Visit: `http://your-server:5001`
- Try any search query (complex queries are auto-converted)
- Should return relevant tweets

### Test Posting
- Search for tweets
- Click "Post Reply" on any tweet
- Should successfully post reply

### Test Token Refresh
- Check: `http://your-server:5001/health`
- Should show token status and expiration

## 🛠️ Troubleshooting

### Bot Not Initialized
```bash
# Check environment variables
python startup_validation.py

# Re-run OAuth if needed
python run_oauth.py
```

### Search Returns 0 Tweets
- Complex queries are automatically converted
- Try simpler keywords: "sportsbook", "betting", "florida"
- Check rate limits: `http://your-server:5001/status`

### Token Errors
- Tokens auto-refresh before expiration
- Check token status: `http://your-server:5001/token_status`
- Re-authenticate if needed: `python run_oauth.py`

## 📊 Monitoring

### Health Check
```bash
curl http://your-server:5001/health
```

### Status Endpoint
```bash
curl http://your-server:5001/status
```

## 🔒 Security Notes

- Never commit `.env` file to version control
- Use environment variables in production
- Rotate API keys regularly
- Monitor rate limits

## 🚀 Deployment Platforms

### Heroku
```bash
# Add Procfile
echo "web: gunicorn -w 4 -b 0.0.0.0:$PORT web:app" > Procfile

# Deploy
git add .
git commit -m "Production deployment"
git push heroku main
```

### DigitalOcean App Platform
- Upload code
- Set environment variables in dashboard
- Deploy

### AWS EC2
```bash
# Install dependencies
pip install -r requirements-prod.txt

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:80 web:app
```

## ✅ Production Checklist

- [ ] Environment variables configured
- [ ] OAuth tokens obtained
- [ ] `startup_validation.py` passes
- [ ] Search functionality works
- [ ] Posting functionality works
- [ ] Token refresh works
- [ ] Health check responds
- [ ] Rate limits monitored
- [ ] Error handling graceful
- [ ] Logs configured

## 🎯 Core Features That Always Work

1. **Search Any Query**: Complex queries auto-converted to API-compatible format
2. **Find Relevant Tweets**: Returns tweets with relevance scoring
3. **Post Replies**: Automatic token refresh before posting
4. **Token Management**: Proactive refresh prevents expiration
5. **Error Handling**: Graceful failures with helpful suggestions
6. **Health Monitoring**: Real-time status and token health

Your bot is production-ready! 🚀
