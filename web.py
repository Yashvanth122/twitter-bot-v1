#!/usr/bin/env python3
"""
Twitter Bot - Web Frontend
Simple Flask web interface for bot control
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from bot import TwitterBot
import json
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Initialize bot with error handling
try:
    bot = TwitterBot()
    print("✅ Twitter Bot initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize Twitter Bot: {e}")
    bot = None

# Store current session data
current_session = {
    'query': '',
    'tweets': [],
    'relevant_tweets': [],
    'posted_replies': []
}

@app.route('/')
def index():
    """Main page with search form"""
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check endpoint for production monitoring"""
    health_status = {
        'status': 'healthy' if bot else 'unhealthy',
        'timestamp': datetime.now().isoformat(),
        'bot_initialized': bot is not None,
        'environment_loaded': os.getenv('CLIENT_ID') is not None
    }
    
    if bot:
        try:
            # Check token status
            token_status = bot.auth.token_manager.get_token_status()
            health_status['token_status'] = token_status
        except Exception as e:
            health_status['token_error'] = str(e)
    
    return jsonify(health_status)

@app.route('/search', methods=['POST'])
def search():
    """Handle search request with improved error handling"""
    if not bot:
        return jsonify({
            'success': False,
            'error': 'Bot not initialized. Please check your configuration and restart the application.',
            'suggestions': ['Run: python startup_validation.py', 'Check your .env file', 'Complete OAuth setup']
        })
    
    query = request.form.get('query', '').strip()
    
    if not query:
        return jsonify({'error': 'Please enter a search query'})
    
    # Store original query in session
    current_session['query'] = query
    
    try:
        # Search for tweets (now with proper validation and error handling)
        search_result = bot.search_tweets(query, max_results=20)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Search failed: {str(e)}',
            'suggestions': ['Check your internet connection', 'Verify API credentials', 'Try again later']
        })
    
    if search_result['success']:
        # Analyze tweets for relevance
        relevant_tweets = bot.analyze_tweets(search_result['tweets'])
        
        # Store results in session
        current_session['tweets'] = search_result['tweets']
        current_session['relevant_tweets'] = relevant_tweets
        
        return jsonify({
            'success': True,
            'total_tweets': search_result['count'],
            'relevant_tweets': len(relevant_tweets),
            'tweets': relevant_tweets,
            'query_used': search_result.get('query_used', query)
        })
    else:
        # Enhanced error handling with suggestions
        error_msg = search_result['error']
        suggestions = search_result.get('suggestions', [])
        
        # Provide specific error messages based on error type
        if 'Rate limit exceeded' in error_msg:
            error_msg = 'Rate limit exceeded. Please wait 15 minutes before searching again. Twitter allows 1 search per 15 minutes on the free tier.'
        elif 'Invalid query' in error_msg:
            error_msg = f"Query validation failed: {error_msg}"
        elif 'Bad Request' in error_msg:
            error_msg = f"Invalid query format: {error_msg}"
        elif 'Authentication failed' in error_msg:
            error_msg = "Authentication failed. Please check your API credentials."
        elif 'Access forbidden' in error_msg:
            error_msg = f"Access denied: {error_msg}"
        
        return jsonify({
            'success': False,
            'error': error_msg,
            'suggestions': suggestions,
            'rate_limit_reset': search_result.get('rate_limit_reset')
        })

@app.route('/results')
def results():
    """Show search results"""
    return render_template('results.html', 
                         session=current_session)

@app.route('/post_reply', methods=['POST'])
def post_reply():
    """Post a reply to a tweet"""
    data = request.get_json()
    tweet_id = data.get('tweet_id')
    reply_text = data.get('reply_text')
    
    if not tweet_id or not reply_text:
        return jsonify({'error': 'Missing tweet_id or reply_text'})
    
    # Post the reply
    result = bot.post_reply(tweet_id, reply_text)
    
    if result['success']:
        # Track posted reply
        current_session['posted_replies'].append({
            'tweet_id': tweet_id,
            'reply_tweet_id': result['reply_tweet_id'],
            'reply_text': reply_text,
            'posted_at': datetime.now().isoformat()
        })
        
        return jsonify({
            'success': True,
            'reply_tweet_id': result['reply_tweet_id']
        })
    else:
        return jsonify({
            'success': False,
            'error': result['error']
        })

@app.route('/status')
def status():
    """Get bot status"""
    rate_limits = bot.get_rate_limit_status()
    token_status = bot.auth.get_token_status()
    
    return jsonify({
        'session': current_session,
        'rate_limits': rate_limits,
        'token_status': token_status,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/oauth_setup')
def oauth_setup():
    """Check if OAuth setup is needed"""
    try:
        needs_setup = bot.auth.token_manager.needs_oauth_setup()
        return jsonify({
            'success': True,
            'needs_oauth_setup': needs_setup,
            'message': 'OAuth setup required' if needs_setup else 'OAuth setup complete',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        })

@app.route('/token_status')
def token_status():
    """Get current token status"""
    try:
        token_status = bot.auth.get_token_status()
        return jsonify({
            'success': True,
            'token_status': token_status,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        })

@app.route('/rate_limit')
def rate_limit():
    """Check current rate limit status"""
    try:
        # Check if we have a recent response from the API
        if hasattr(bot.api, 'last_response') and bot.api.last_response:
            headers = bot.api.last_response.headers
            return jsonify({
                'status_code': bot.api.last_response.status_code,
                'rate_limit_remaining': headers.get('x-rate-limit-remaining', 'N/A'),
                'rate_limit_reset': headers.get('x-rate-limit-reset', 'N/A'),
                'rate_limit_limit': headers.get('x-rate-limit-limit', 'N/A'),
                'response_text': bot.api.last_response.text[:200] if bot.api.last_response.text else 'No response text'
            })
        else:
            return jsonify({'error': 'No recent API call to check rate limits'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/clear_session', methods=['POST'])
def clear_session():
    """Clear current session"""
    global current_session
    current_session = {
        'query': '',
        'tweets': [],
        'relevant_tweets': [],
        'posted_replies': []
    }
    return jsonify({'success': True})

@app.route('/refresh-tokens', methods=['POST'])
def refresh_tokens():
    """Scheduled endpoint to refresh tokens (for production)"""
    try:
        if bot and bot.auth.token_manager.refresh_access_token():
            return jsonify({'success': True, 'message': 'Tokens refreshed successfully'})
        else:
            return jsonify({'success': False, 'message': 'Token refresh failed - manual OAuth required'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)
