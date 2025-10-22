# Twitter Bot V1 - Complete Product

A complete Twitter bot with web interface that searches for tweets about sportsbook limits and betting issues, then posts contextual replies about Novig's P2P betting exchange.

## 🚀 Features

- **Web Interface**: Clean, modern web UI for search and reply management
- **Smart Search**: Find tweets about sportsbook limits, payout delays, KYC issues
- **AI Analysis**: Automatically categorize tweets by relevance and generate contextual replies
- **Human Approval**: Review and approve replies before posting
- **Rate Limit Aware**: Respects Twitter's API rate limits
- **OAuth 2.0**: Secure authentication with PKCE flow
- **Session Management**: Track searches, replies, and bot status

## 🛠️ Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Copy `.env.example` to `.env` and fill in your Twitter API credentials:
   ```bash
   cp .env.example .env
   ```

3. **Run the Web App**:
   ```bash
   python web.py
   ```

4. **Access the Interface**:
   Open your browser to `http://localhost:5001`

## 🎯 Usage

### Web Interface
1. **Search**: Enter a query like "sportsbook limits" or "payout delayed"
2. **Review**: See relevant tweets with generated replies
3. **Approve**: Click "Post Reply" to send approved replies
4. **Track**: Monitor posted replies and bot status

### Example Queries
- `sportsbook limits` - Find tweets about betting limits
- `payout delayed` - Find tweets about withdrawal issues  
- `kyc verification` - Find tweets about identity verification
- `fan duel limit` - Find tweets about specific platform limits
- `betting restricted` - Find tweets about betting restrictions

## 📊 API Endpoints Used

- `GET /2/tweets/search/recent` - Search for recent tweets
- `GET /2/tweets/:id` - Get tweet details
- `POST /2/tweets` - Create tweets/replies
- `DELETE /2/tweets/:id` - Delete tweets

## ⚡ Rate Limits

- **Search**: 1 request per 15 minutes (free tier)
- **Post**: 17 tweets per 24 hours (free tier)
- **Get**: 75 requests per 15 minutes (free tier)

## 📁 Files

- `web.py` - Flask web application
- `bot.py` - Core bot logic and analysis
- `auth.py` - Authentication and token management
- `twitter_api.py` - Twitter API wrapper
- `templates/` - HTML templates for web interface
- `requirements.txt` - Python dependencies

## 🔐 Environment Variables

- `APP_BEARER_TOKEN` - App-only bearer token for read operations
- `CLIENT_ID` - OAuth 2.0 client ID
- `CLIENT_SECRET` - OAuth 2.0 client secret
- `REDIRECT_URI` - OAuth 2.0 redirect URI
- `USER_ACCESS_TOKEN` - User access token for posting
- `REFRESH_TOKEN` - Refresh token for token renewal

## 🎨 Web Interface

The web interface provides:
- **Search Form**: Input queries with example suggestions
- **Results Page**: View relevant tweets with generated replies
- **Approval System**: Review and approve replies before posting
- **Status Tracking**: Monitor bot activity and rate limits
- **Session Management**: Clear and reset bot sessions

## ✅ Compliance

This bot follows Twitter's automation rules and bot guidelines. All replies are contextual and provide value to users discussing betting-related issues. The human approval system ensures quality control and compliance.