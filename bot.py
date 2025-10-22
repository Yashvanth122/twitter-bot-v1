#!/usr/bin/env python3
"""
Twitter Bot - Core Logic
Handles search, analysis, and reply generation
"""

from twitter_api import TwitterAPI
from auth import TwitterAuth
import time
import json
from datetime import datetime

class TwitterBot:
    def __init__(self):
        self.api = TwitterAPI()
        self.auth = TwitterAuth()
        
        # Reply templates for different scenarios
        self.reply_templates = {
            'limits': "I understand the frustration with betting limits. Peer-to-peer exchanges like Novig let users set their own limits rather than having them imposed by the house. Hope this helps! [I'm with Novig]",
            'payouts': "Payout delays can be frustrating. P2P betting exchanges often have faster processing since users trade directly with each other. Just sharing info that might help! [I'm with Novig]",
            'kyc': "KYC requirements vary by platform and jurisdiction. P2P exchanges can sometimes have different verification processes. Hope this context helps! [I'm with Novig]",
            'general': "Betting regulations and platform policies can be complex. P2P exchanges offer different approaches to traditional sportsbooks. Hope this info helps! [I'm with Novig]"
        }
    
    def search_tweets(self, query, max_results=10):
        """Search for tweets using the provided query"""
        print(f"🔍 Searching for: {query}")
        
        try:
            result = self.api.search_recent_tweets(query, max_results)
            
            # Handle new API response format
            if result and result.get('success'):
                tweets = result.get('tweets', [])
                print(f"✅ Found {len(tweets)} tweets")
                return {
                    'success': True,
                    'tweets': tweets,
                    'count': result.get('count', len(tweets)),
                    'query_used': result.get('query_used', query)
                }
            else:
                # Handle error response
                error_msg = result.get('error', 'No tweets found') if result else 'No tweets found'
                suggestions = result.get('suggestions', []) if result else []
                return {
                    'success': False,
                    'error': error_msg,
                    'suggestions': suggestions,
                    'tweets': [],
                    'count': 0
                }
                
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'tweets': [],
                'count': 0
            }
    
    def analyze_tweet(self, tweet):
        """Analyze a tweet to determine relevance and generate reply"""
        text = tweet.get('text', '').lower()
        
        # Keywords for different categories
        keywords = {
            'limits': ['limited', 'limit', 'restricted', 'ban', 'banned', 'max bet'],
            'payouts': ['payout', 'withdrawal', 'cash out', 'money', 'funds'],
            'kyc': ['kyc', 'verification', 'identity', 'documents', 'verify'],
            'general': ['sportsbook', 'betting', 'wager', 'odds', 'vig', 'fan duel', 'draftkings', 'betmgm']
        }
        
        # Find matching keywords
        matched_categories = []
        for category, words in keywords.items():
            if any(word in text for word in words):
                matched_categories.append(category)
        
        # Determine if tweet is relevant
        relevant = len(matched_categories) > 0
        
        # Generate reply based on primary category
        reply_template = 'general'
        if 'limits' in matched_categories:
            reply_template = 'limits'
        elif 'payouts' in matched_categories:
            reply_template = 'payouts'
        elif 'kyc' in matched_categories:
            reply_template = 'kyc'
        
        reply_text = self.reply_templates[reply_template]
        
        # Ensure reply is under 280 characters
        if len(reply_text) > 280:
            reply_text = reply_text[:277] + "..."
        
        return {
            'tweet_id': tweet['id'],
            'text': tweet['text'],
            'author_id': tweet['author_id'],
            'created_at': tweet['created_at'],
            'relevant': relevant,
            'categories': matched_categories,
            'reply_template': reply_template,
            'reply_text': reply_text,
            'reply_length': len(reply_text)
        }
    
    def analyze_tweets(self, tweets):
        """Analyze multiple tweets and return relevant ones with replies"""
        relevant_tweets = []
        
        for tweet in tweets:
            analysis = self.analyze_tweet(tweet)
            if analysis['relevant']:
                relevant_tweets.append(analysis)
        
        return relevant_tweets
    
    def post_reply(self, tweet_id, reply_text):
        """Post a reply to a specific tweet"""
        print(f"✍️ Posting reply to tweet {tweet_id}")
        
        try:
            result = self.api.create_tweet(reply_text, reply_to_tweet_id=tweet_id)
            
            if result and 'data' in result:
                reply_tweet_id = result['data']['id']
                print(f"✅ Successfully posted reply: {reply_tweet_id}")
                return {
                    'success': True,
                    'reply_tweet_id': reply_tweet_id,
                    'original_tweet_id': tweet_id
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to post reply',
                    'original_tweet_id': tweet_id
                }
                
        except Exception as e:
            print(f"❌ Failed to post reply: {e}")
            return {
                'success': False,
                'error': str(e),
                'original_tweet_id': tweet_id
            }
    
    def get_rate_limit_status(self):
        """Get current rate limit status"""
        # This would ideally check actual rate limits from API responses
        # For now, return basic info
        return {
            'search_remaining': 'Check API response headers',
            'post_remaining': 'Check API response headers',
            'last_search': 'Unknown',
            'last_post': 'Unknown'
        }
    
    def save_session(self, session_data):
        """Save session data to file"""
        try:
            with open('bot_session.json', 'w') as f:
                json.dump(session_data, f, indent=2)
        except Exception as e:
            print(f"❌ Failed to save session: {e}")
    
    def load_session(self):
        """Load session data from file"""
        try:
            with open('bot_session.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
        except Exception as e:
            print(f"❌ Failed to load session: {e}")
            return {}
