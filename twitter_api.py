import requests
from auth import TwitterAuth
from query_validator import QueryValidator
import logging

# Configure logging
logger = logging.getLogger(__name__)

class TwitterAPI:
    def __init__(self):
        self.auth = TwitterAuth()
        self.base_url = "https://api.x.com/2"
        self.last_response = None
        self.query_validator = QueryValidator()
    
    def search_recent_tweets(self, query: str, max_results: int = 10):
        """
        Search recent tweets with proper error handling
        
        Args:
            query: Search query string
            max_results: Maximum number of results (default 10, max 100)
        
        Returns:
            API response data with error handling
        """
        # Validate query first
        validation = self.query_validator.validate_query(query)
        
        # If query is invalid or has warnings, try to convert it
        if not validation['valid'] or validation['warnings']:
            logger.warning(f"⚠️ Query has issues: {validation['errors'] + validation['warnings']}")
            
            # Try to convert complex query
            converted_query = self.query_validator.convert_complex_query(query)
            
            if converted_query and converted_query != query.lower():
                logger.info(f"🔄 Converting complex query: '{query}' -> '{converted_query}'")
                query = converted_query
                
                # Re-validate the converted query
                validation = self.query_validator.validate_query(query)
                
                if not validation['valid']:
                    logger.error(f"❌ Converted query still invalid: {validation['errors']}")
                    return {
                        'success': False,
                        'error': f"Query validation failed: {'; '.join(validation['errors'])}",
                        'suggestions': validation['suggestions'] + [f'Try: "{converted_query}"'],
                        'tweets': [],
                        'count': 0
                    }
            else:
                logger.error(f"❌ Query validation failed: {validation['errors']}")
                return {
                    'success': False,
                    'error': f"Invalid query: {'; '.join(validation['errors'])}",
                    'suggestions': validation['suggestions'],
                    'tweets': [],
                    'count': 0
                }
        
        # Use optimized query
        optimized_query = self.query_validator.build_optimized_query(query)
        
        url = f"{self.base_url}/tweets/search/recent"
        
        params = {
            'query': optimized_query,
            'tweet.fields': 'created_at,public_metrics,lang,author_id,conversation_id,text',
            'expansions': 'author_id',
            'user.fields': 'username,verified,public_metrics',
            'max_results': min(max_results, 100)  # API limit is 100
        }
        
        try:
            logger.info(f"🔍 Searching with query: {optimized_query}")
            response = requests.get(
                url,
                headers=self.auth.get_app_headers(),
                params=params
            )
            
            # Store response for rate limit checking
            self.last_response = response
            
            logger.info(f"Search API Response Status: {response.status_code}")
            logger.info(f"Rate Limit Remaining: {response.headers.get('x-rate-limit-remaining', 'N/A')}")
            
            # Handle different response codes based on X API documentation
            if response.status_code == 200:
                data = response.json()
                tweets = data.get('data', [])
                logger.info(f"✅ Found {len(tweets)} tweets")
                return {
                    'success': True,
                    'tweets': tweets,
                    'count': len(tweets),
                    'query_used': optimized_query
                }
            
            elif response.status_code == 400:
                # Bad Request - invalid query parameters
                error_data = response.json() if response.content else {}
                error_msg = self.parse_error_response(error_data, 'Bad Request')
                logger.error(f"❌ Bad Request: {error_msg}")
                return {
                    'success': False,
                    'error': f"Invalid query parameters: {error_msg}",
                    'suggestions': self.query_validator.get_query_suggestions(query),
                    'tweets': [],
                    'count': 0
                }
            
            elif response.status_code == 401:
                # Unauthorized - authentication issue
                logger.error("❌ Authentication failed")
                return {
                    'success': False,
                    'error': 'Authentication failed. Please check your API credentials.',
                    'tweets': [],
                    'count': 0
                }
            
            elif response.status_code == 403:
                # Forbidden - access not allowed
                error_data = response.json() if response.content else {}
                error_msg = self.parse_error_response(error_data, 'Access Forbidden')
                logger.error(f"❌ Forbidden: {error_msg}")
                return {
                    'success': False,
                    'error': f"Access forbidden: {error_msg}",
                    'tweets': [],
                    'count': 0
                }
            
            elif response.status_code == 429:
                # Too Many Requests - rate limit exceeded
                reset_time = response.headers.get('x-rate-limit-reset', 'Unknown')
                logger.error(f"❌ Rate limit exceeded. Reset at: {reset_time}")
                return {
                    'success': False,
                    'error': 'Rate limit exceeded. Please wait 15 minutes before searching again.',
                    'rate_limit_reset': reset_time,
                    'tweets': [],
                    'count': 0
                }
            
            else:
                # Other error codes
                error_data = response.json() if response.content else {}
                error_msg = self.parse_error_response(error_data, f'HTTP {response.status_code}')
                logger.error(f"❌ API Error {response.status_code}: {error_msg}")
                return {
                    'success': False,
                    'error': f"API Error {response.status_code}: {error_msg}",
                    'tweets': [],
                    'count': 0
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Request error: {e}")
            return {
                'success': False,
                'error': f"Network error: {str(e)}",
                'tweets': [],
                'count': 0
            }
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'tweets': [],
                'count': 0
            }
    
    def parse_error_response(self, error_data: dict, default_message: str) -> str:
        """Parse X API error response"""
        if not error_data:
            return default_message
        
        # Extract error details from X API error format
        title = error_data.get('title', default_message)
        detail = error_data.get('detail', '')
        reason = error_data.get('reason', '')
        
        if detail:
            return f"{title}: {detail}"
        elif reason:
            return f"{title}: {reason}"
        else:
            return title
    
    def get_tweet_by_id(self, tweet_id: str):
        """
        Test GET /2/tweets/:id endpoint
        
        Args:
            tweet_id: The ID of the tweet to retrieve
        
        Returns:
            API response data
        """
        url = f"{self.base_url}/tweets/{tweet_id}"
        
        params = {
            'tweet.fields': 'created_at,public_metrics,lang,author_id,conversation_id,text',
            'expansions': 'author_id',
            'user.fields': 'username,verified,public_metrics'
        }
        
        try:
            response = requests.get(
                url,
                headers=self.auth.get_app_headers(),
                params=params
            )
            
            print(f"Get Tweet API Response Status: {response.status_code}")
            print(f"Rate Limit Remaining: {response.headers.get('x-rate-limit-remaining', 'N/A')}")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Get tweet failed: {response.text}")
                return None
                
        except Exception as e:
            print(f"Get tweet error: {e}")
            return None
    
    def create_tweet(self, text: str, reply_to_tweet_id: str = None):
        """
        Test POST /2/tweets endpoint
        
        Args:
            text: The text content of the tweet
            reply_to_tweet_id: Optional tweet ID to reply to
        
        Returns:
            API response data
        """
        url = f"{self.base_url}/tweets"
        
        data = {
            "text": text
        }
        
        # Add reply information if replying to a tweet
        if reply_to_tweet_id:
            data["reply"] = {
                "in_reply_to_tweet_id": reply_to_tweet_id
            }
        
        try:
            response = requests.post(
                url,
                headers=self.auth.get_user_headers(),  # Use OAuth 2.0 Bearer token
                json=data
            )
            
            # Store response for error checking
            self.last_response = response
            
            print(f"Create Tweet API Response Status: {response.status_code}")
            print(f"Rate Limit Remaining: {response.headers.get('x-rate-limit-remaining', 'N/A')}")
            
            if response.status_code in [200, 201]:
                return response.json()
            else:
                print(f"Create tweet failed: {response.text}")
                return None
                
        except Exception as e:
            print(f"Create tweet error: {e}")
            return None
    
    def delete_tweet(self, tweet_id: str):
        """
        Test DELETE /2/tweets/:id endpoint
        
        Args:
            tweet_id: The ID of the tweet to delete
        
        Returns:
            API response data
        """
        url = f"{self.base_url}/tweets/{tweet_id}"
        
        try:
            response = requests.delete(
                url,
                headers=self.auth.get_user_headers()  # Use OAuth 2.0 Bearer token
            )
            
            print(f"Delete Tweet API Response Status: {response.status_code}")
            print(f"Rate Limit Remaining: {response.headers.get('x-rate-limit-remaining', 'N/A')}")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Delete tweet failed: {response.text}")
                return None
                
        except Exception as e:
            print(f"Delete tweet error: {e}")
            return None
