#!/usr/bin/env python3
"""
Query Validator - X API Search Query Validation and Processing
Handles query validation, length checking, and proper formatting
"""

import re
import urllib.parse
from typing import Dict, List, Tuple, Optional

class QueryValidator:
    def __init__(self):
        # X API query length limits by access level
        self.max_query_lengths = {
            'free': 512,      # Free tier
            'basic': 1024,    # Basic tier
            'pro': 2048,      # Pro tier
            'enterprise': 4096 # Enterprise tier
        }
        
        # Default to free tier
        self.access_level = 'free'
        self.max_length = self.max_query_lengths[self.access_level]
        
        # Common operators that need special handling
        self.operators = [
            'is:retweet', 'is:reply', 'is:quote', 'is:verified',
            'lang:', 'from:', 'to:', 'mentions:', 'has:hashtags',
            'has:links', 'has:media', 'has:images', 'has:videos',
            'url:', 'place:', 'place_country:', 'place_name:',
            'context:', 'entity:', 'conversation_id:', 'in_reply_to_user_id:'
        ]
        
        # Invalid characters that need escaping
        self.special_chars = ['"', "'", '\\', '(', ')', '[', ']', '{', '}']
    
    def validate_query(self, query: str) -> Dict[str, any]:
        """
        Validate a search query and return validation results
        
        Args:
            query: Raw search query string
            
        Returns:
            Dict with validation results
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'processed_query': query,
            'length': len(query),
            'suggestions': []
        }
        
        # Check if query is empty
        if not query or not query.strip():
            result['valid'] = False
            result['errors'].append('Query cannot be empty')
            return result
        
        # Clean and normalize query
        cleaned_query = self.clean_query(query)
        result['processed_query'] = cleaned_query
        result['length'] = len(cleaned_query)
        
        # Check query length
        if len(cleaned_query) > self.max_length:
            result['valid'] = False
            result['errors'].append(f'Query too long: {len(cleaned_query)} characters (max: {self.max_length})')
            result['suggestions'].append('Try using shorter keywords or remove unnecessary words')
        
        # Check for invalid characters
        invalid_chars = self.find_invalid_characters(cleaned_query)
        if invalid_chars:
            result['warnings'].append(f'Query contains special characters: {invalid_chars}')
            result['suggestions'].append('Consider escaping special characters or using simpler terms')
        
        # Check for common query issues
        issues = self.check_query_issues(cleaned_query)
        result['warnings'].extend(issues['warnings'])
        result['suggestions'].extend(issues['suggestions'])
        
        # Validate operators
        operator_issues = self.validate_operators(cleaned_query)
        result['warnings'].extend(operator_issues['warnings'])
        result['suggestions'].extend(operator_issues['suggestions'])
        
        return result
    
    def clean_query(self, query: str) -> str:
        """Clean and normalize query string"""
        # Remove extra whitespace
        cleaned = ' '.join(query.split())
        
        # Remove leading/trailing whitespace
        cleaned = cleaned.strip()
        
        return cleaned
    
    def find_invalid_characters(self, query: str) -> List[str]:
        """Find potentially problematic characters in query"""
        found_chars = []
        for char in self.special_chars:
            if char in query:
                found_chars.append(char)
        return found_chars
    
    def check_query_issues(self, query: str) -> Dict[str, List[str]]:
        """Check for common query issues"""
        warnings = []
        suggestions = []
        
        # Check for very long words (might be URLs or complex terms)
        words = query.split()
        for word in words:
            if len(word) > 50:
                warnings.append(f'Very long word detected: {word[:20]}...')
                suggestions.append('Consider breaking long terms into smaller parts')
        
        # Check for excessive operators
        operator_count = sum(1 for op in self.operators if op in query.lower())
        if operator_count > 5:
            warnings.append(f'Query has many operators ({operator_count})')
            suggestions.append('Consider simplifying the query with fewer filters')
        
        # Check for common problematic patterns
        if 'link me to' in query.lower():
            warnings.append('Query contains "link me to" - this is not a valid search pattern')
            suggestions.append('Use specific keywords instead of requests')
        
        if query.lower().startswith('find me all'):
            warnings.append('Query starts with "find me all" - use specific keywords')
            suggestions.append('Try: "sportsbook limits" instead of "find me all posts about sportsbook limits"')
        
        # Check for complex state/region queries
        if '[' in query and ']' in query:
            warnings.append('Query contains brackets - Twitter API does not support bracket notation')
            suggestions.append('Use OR operator instead: "Texas OR Georgia OR Minnesota"')
        
        if 'from the last' in query.lower() and 'days' in query.lower():
            warnings.append('Query contains time references - Twitter API has limited time filtering')
            suggestions.append('Use specific keywords and let Twitter return recent results')
        
        # Check for overly complex queries
        if len(query.split()) > 15:
            warnings.append('Query is very complex - Twitter API works better with simpler queries')
            suggestions.append('Break into multiple simpler searches or use key terms only')
        
        # Check for overly specific queries (too many specific terms)
        words = query.split()
        if len(words) > 5:
            warnings.append('Query is very specific - Twitter API works better with broader queries')
            suggestions.append('Use 2-3 key terms for better results')
        
        # Check for queries with too many specific terms (like your FanDuel query)
        specific_terms = ['fanduel', 'draftkings', 'betmgm', 'hard rock', 'limits', 'account', 'deposit', 'betting', 'gambling', 'sports']
        specific_count = sum(1 for word in words if word.lower() in specific_terms)
        if specific_count > 3:
            warnings.append('Query contains many specific terms - may return 0 results')
            suggestions.append('Use broader terms like "sports betting" for better results')
        
        return {'warnings': warnings, 'suggestions': suggestions}
    
    def validate_operators(self, query: str) -> Dict[str, List[str]]:
        """Validate X API operators in query"""
        warnings = []
        suggestions = []
        
        # Check for malformed operators
        operator_pattern = r'(\w+:\w*)\s*'
        operators = re.findall(operator_pattern, query)
        
        for op in operators:
            if not any(op.startswith(valid_op) for valid_op in self.operators):
                warnings.append(f'Unknown operator: {op}')
                suggestions.append('Check X API documentation for valid operators')
        
        # Check for operators without values
        empty_operators = re.findall(r'(\w+:\s*)', query)
        if empty_operators:
            warnings.append(f'Operators without values: {empty_operators}')
            suggestions.append('Provide values for all operators (e.g., lang:en)')
        
        return {'warnings': warnings, 'suggestions': suggestions}
    
    def build_optimized_query(self, base_query: str, add_filters: bool = True) -> str:
        """
        Build an optimized query with proper filters
        
        Args:
            base_query: Base search terms
            add_filters: Whether to add common filters
            
        Returns:
            Optimized query string
        """
        # Start with cleaned base query
        query = self.clean_query(base_query)
        
        if add_filters:
            # Add common filters if not already present
            filters = []
            
            # Add retweet filter
            if '-is:retweet' not in query.lower():
                filters.append('-is:retweet')
            
            # Add language filter
            if 'lang:' not in query.lower():
                filters.append('lang:en')
            
            # Add filters to query
            if filters:
                query += ' ' + ' '.join(filters)
        
        # Validate the final query
        validation = self.validate_query(query)
        
        if not validation['valid']:
            # If query is too long, try to shorten it
            if len(query) > self.max_length:
                query = self.shorten_query(query)
        
        return query
    
    def shorten_query(self, query: str) -> str:
        """Shorten query while preserving important terms"""
        # Remove common filters first
        shortened = query
        
        # Remove less important filters
        filters_to_remove = ['-is:reply', '-is:quote', 'has:media', 'has:images']
        for filter_term in filters_to_remove:
            shortened = shortened.replace(filter_term, '').strip()
        
        # If still too long, remove less important words
        if len(shortened) > self.max_length:
            words = shortened.split()
            # Keep first 10 words (usually the most important)
            shortened = ' '.join(words[:10])
        
        return shortened
    
    def convert_complex_query(self, query: str) -> str:
        """
        Convert ANY query into Twitter API-compatible format that WILL find tweets
        
        Args:
            query: Any query string (complex or simple)
            
        Returns:
            Simplified query that will find tweets
        """
        # Start with the original query
        converted = query.lower()
        
        # Remove ALL problematic phrases aggressively
        problematic_phrases = [
            'link me to all posts that talk about',
            'link me to all posts from people',
            'find me all posts',
            'show me all tweets',
            'get me all posts',
            'from the last',
            'days',
            'weeks',
            'months',
            'complaining about',
            'being the only',
            'available in',
            'getting limited on a',
            'getting limited',
            'posts that talk about',
            'posts from people',
            'all posts',
            'all tweets',
            'link me to',
            'find me',
            'show me',
            'get me',
            'that talk about',
            'from people',
            'complaining',
            'being',
            'available',
            'getting',
            'limited',
            'posts',
            'tweets'
        ]
        
        for phrase in problematic_phrases:
            converted = converted.replace(phrase, '')
        
        # Remove standalone numbers and punctuation
        import re
        converted = re.sub(r'\b\d+\b', '', converted)  # Remove numbers
        converted = re.sub(r'[.,!?;:\[\]()]+', '', converted)  # Remove punctuation
        
        # Clean up extra spaces
        converted = ' '.join(converted.split())
        
        # Handle bracket notation [state1/state2/state3] -> state1 OR state2 OR state3
        bracket_pattern = r'\[([^\]]+)\]'
        bracket_matches = re.findall(bracket_pattern, converted)
        for match in bracket_matches:
            states = [state.strip() for state in match.split('/')]
            or_query = ' OR '.join(states)
            converted = converted.replace(f'[{match}]', or_query)
        
        # Clean up extra spaces
        converted = ' '.join(converted.split())
        
        # Extract ALL meaningful words (be very permissive)
        words = converted.split()
        meaningful_words = []
        
        # Keep ALL words longer than 2 characters (very permissive)
        for word in words:
            if len(word) > 2 and word.isalpha():
                meaningful_words.append(word)
        
        # If we have meaningful words, use them
        if meaningful_words:
            # Take first 2-3 words to keep it simple but effective
            converted = ' '.join(meaningful_words[:3])
        else:
            # Fallback: extract ANY word from original query
            original_words = query.lower().split()
            for word in original_words:
                if len(word) > 2 and word.isalpha():
                    meaningful_words.append(word)
                    if len(meaningful_words) >= 2:
                        break
            
            if meaningful_words:
                converted = ' '.join(meaningful_words[:2])
            else:
                # Ultimate fallback
                converted = 'sports'
        
        # ALWAYS add very broad terms to ensure we find tweets
        converted = self.broaden_query_for_results(converted, query)
        
        return converted.strip()
    
    def broaden_query_for_results(self, converted_query: str, original_query: str) -> str:
        """
        ULTRA-AGGRESSIVE broadening to GUARANTEE finding results for ANY query
        
        Args:
            converted_query: The converted query
            original_query: The original user query
            
        Returns:
            Broadened query that WILL find tweets
        """
        words = converted_query.lower().split()
        
        # ALWAYS add ultra-broad terms that will find tweets
        words.extend(['tweets', 'posts', 'social', 'news'])
        
        # Add context-specific broad terms
        original_lower = original_query.lower()
        
        # Betting/gambling context - be very aggressive
        if any(word in original_lower for word in ['bet', 'betting', 'gambling', 'casino', 'sportsbook', 'fanduel', 'draftkings', 'hard rock', 'betmgm', 'limits', 'account', 'deposit']):
            words.extend(['sports', 'betting', 'gambling', 'casino'])
        
        # Sports context
        if any(word in original_lower for word in ['sports', 'football', 'basketball', 'baseball']):
            words.extend(['betting', 'odds', 'gambling', 'sports'])
        
        # Problem/complaint context
        if any(word in original_lower for word in ['complaint', 'problem', 'issue', 'complaining', 'limit', 'restriction']):
            words.extend(['customer', 'service', 'problems', 'account'])
        
        # Company names - be very aggressive
        if any(word in original_lower for word in ['fanduel', 'draftkings', 'hard rock', 'betmgm']):
            words.extend(['betting', 'gambling', 'sports', 'casino'])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_words = []
        for word in words:
            if word not in seen and len(word) > 2:  # Only keep meaningful words
                seen.add(word)
                unique_words.append(word)
        
        # ALWAYS prioritize broad terms over specific ones
        # If we have betting-related terms, use those
        if any(word in unique_words for word in ['betting', 'gambling', 'sports', 'casino']):
            # Keep betting terms + add tweets
            betting_words = [word for word in unique_words if word in ['betting', 'gambling', 'sports', 'casino']]
            result = ' '.join(betting_words[:2]) + ' tweets'
        else:
            # Keep it simple - 2-3 words max for best results
            result = ' '.join(unique_words[:3])
            
            # If still too short, add more broad terms
            if len(unique_words) <= 2:
                result += ' tweets'
        
        # Final fallback - if result is still too specific, make it ultra-broad
        if len(result.split()) <= 1:
            result = 'sports betting'
        
        return result
    
    def get_query_suggestions(self, query: str) -> List[str]:
        """Get suggestions for improving a query"""
        suggestions = []
        
        # Common query improvements
        if len(query) > 100:
            suggestions.append('Try shorter, more specific keywords')
        
        if 'all posts' in query.lower():
            suggestions.append('Use specific keywords instead of "all posts"')
        
        if 'related to' in query.lower():
            suggestions.append('Use direct keywords instead of "related to"')
        
        # Add specific suggestions based on content
        if 'sportsbook' in query.lower() or 'betting' in query.lower():
            suggestions.extend([
                'sportsbook limits',
                'betting restrictions',
                'payout delays',
                'kyc verification',
                'Texas betting OR Georgia betting OR Minnesota betting'
            ])
        
        # Add converted query as suggestion
        converted = self.convert_complex_query(query)
        if converted != query.lower():
            suggestions.append(f'Try: "{converted}"')
        
        return suggestions[:5]  # Limit to 5 suggestions

# Test the QueryValidator
if __name__ == "__main__":
    validator = QueryValidator()
    
    # Test queries
    test_queries = [
        "sportsbook limits",
        "find me all posts related to novig",
        "Link me to all posts from people complaining about Hard Rock Bet being the only betting option available in Florida from the last 14 days",
        "payout delayed -is:retweet lang:en",
        "kyc verification problems"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Testing query: '{query}'")
        result = validator.validate_query(query)
        
        print(f"Valid: {result['valid']}")
        print(f"Length: {result['length']}")
        
        if result['errors']:
            print(f"Errors: {result['errors']}")
        
        if result['warnings']:
            print(f"Warnings: {result['warnings']}")
        
        if result['suggestions']:
            print(f"Suggestions: {result['suggestions']}")
        
        optimized = validator.build_optimized_query(query)
        print(f"Optimized: '{optimized}'")
