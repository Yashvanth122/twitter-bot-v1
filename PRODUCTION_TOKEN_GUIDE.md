# 🚀 Production Deployment Guide - Token Management

## 🚨 **Critical Production Issue: Token Expiration**

### **The Problem:**
- **Access tokens expire** every 2 hours (free tier)
- **Refresh tokens** may not always be provided by Twitter
- **Manual OAuth setup** doesn't work in production

### **Impact:**
- ✅ **Search works** (app-only auth - doesn't expire)
- ❌ **Reply posting fails** (user tokens expire)

## 🔧 **Production Solutions**

### **Option 1: Automated Token Refresh (Recommended)**

**For platforms with persistent storage (VPS, dedicated servers):**

```bash
# 1. Complete OAuth setup locally first
python run_oauth.py

# 2. Copy tokens to production
scp .env production-server:/path/to/app/
scp tokens.json production-server:/path/to/app/

# 3. Deploy with token refresh
python web.py
```

**The system will:**
- ✅ Automatically refresh tokens before expiration
- ✅ Save new tokens to persistent storage
- ✅ Update environment variables
- ✅ Handle refresh failures gracefully

### **Option 2: Scheduled Token Refresh**

**For platforms without persistent storage (Heroku, Railway):**

```bash
# 1. Set up scheduled token refresh
# Add to your deployment platform's scheduler:

# Every 1.5 hours (before 2-hour expiration)
curl -X POST https://your-app.herokuapp.com/refresh-tokens
```

**Add this endpoint to web.py:**
```python
@app.route('/refresh-tokens', methods=['POST'])
def refresh_tokens():
    """Scheduled endpoint to refresh tokens"""
    try:
        if bot and bot.auth.token_manager.refresh_access_token():
            return jsonify({'success': True, 'message': 'Tokens refreshed'})
        else:
            return jsonify({'success': False, 'message': 'Token refresh failed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
```

### **Option 3: External Token Management**

**For enterprise deployments:**

```bash
# Use external token management service
# Examples: AWS Secrets Manager, HashiCorp Vault, etc.

# Set environment variables to point to external service
TOKEN_SERVICE_URL=https://your-token-service.com/api/tokens
TOKEN_SERVICE_API_KEY=your-api-key
```

## 🛠️ **Production Deployment Steps**

### **1. Pre-Deployment Setup**
```bash
# Complete OAuth setup locally
python run_oauth.py

# Validate tokens
python startup_validation.py

# Test token refresh
python -c "
from production_token_manager import ProductionTokenManager
tm = ProductionTokenManager()
print('Token status:', tm.get_token_status())
"
```

### **2. Deploy to Production**

**Heroku:**
```bash
heroku create your-twitter-bot
heroku config:set CLIENT_ID=your_client_id
heroku config:set CLIENT_SECRET=your_client_secret
heroku config:set REDIRECT_URI=https://your-twitter-bot.herokuapp.com/callback
heroku config:set USER_ACCESS_TOKEN=your_access_token
heroku config:set REFRESH_TOKEN=your_refresh_token

# Add scheduled token refresh
heroku addons:create scheduler:standard
# Add job: curl -X POST https://your-twitter-bot.herokuapp.com/refresh-tokens

git push heroku main
```

**Railway:**
```bash
railway login
railway init
railway up
# Set environment variables in Railway dashboard
```

**VPS/Server:**
```bash
# Copy files
scp -r . user@server:/path/to/app/

# Install dependencies
pip install -r requirements-prod.txt

# Run with process manager
pm2 start web.py --name twitter-bot
# Or with systemd
sudo systemctl start twitter-bot
```

### **3. Monitor Token Health**

**Health check endpoint:**
```bash
curl https://your-app.com/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "bot_initialized": true,
  "token_status": {
    "status": "valid",
    "message": "Token valid for 45.2 minutes",
    "expires_at": "2025-10-21T23:45:30.123456",
    "minutes_until_expiry": 45.2
  }
}
```

## 🔄 **Token Refresh Strategies**

### **Strategy 1: Proactive Refresh**
- Refresh tokens 5 minutes before expiration
- Automatic background refresh
- Works for persistent storage

### **Strategy 2: Scheduled Refresh**
- External scheduler refreshes every 1.5 hours
- Works for stateless deployments
- Requires external scheduling service

### **Strategy 3: On-Demand Refresh**
- Refresh when posting fails
- Fallback to search-only mode
- Graceful degradation

## ⚠️ **Production Considerations**

### **Rate Limits:**
- **Search**: 1 request per 15 minutes (free tier)
- **Post**: 1 request per 15 minutes (free tier)
- **Token Refresh**: No rate limit

### **Monitoring:**
- Monitor token expiration
- Alert on refresh failures
- Track API usage

### **Fallback Strategies:**
- Search-only mode when posting fails
- Queue posts for later when tokens refresh
- Notify users of temporary limitations

## 🎯 **Recommended Production Setup**

**For most deployments:**
1. ✅ Use **Option 1** (Automated Token Refresh)
2. ✅ Deploy to **VPS/Server** with persistent storage
3. ✅ Set up **health monitoring**
4. ✅ Implement **graceful fallbacks**

**For cloud platforms:**
1. ✅ Use **Option 2** (Scheduled Token Refresh)
2. ✅ Deploy to **Heroku/Railway**
3. ✅ Set up **external scheduler**
4. ✅ Monitor **token health**

## 🚀 **Your Bot is Production Ready!**

With proper token management, your bot will:
- ✅ **Search reliably** (no token expiration)
- ✅ **Post replies** (with automatic refresh)
- ✅ **Handle failures** (graceful degradation)
- ✅ **Scale automatically** (background refresh)

**The token expiration issue is solvable in production!** 🎉
