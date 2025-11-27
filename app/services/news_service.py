"""
News Aggregation Service for the Weekly Newsletter System.
Fetches, deduplicates, classifies, and ranks news articles from multiple APIs.
"""

from typing import List, Dict, Optional
from datetime import datetime
from difflib import SequenceMatcher
import requests
import urllib3

from app.models.article import Article
from app.models.api_source import APISource
from app.utils.logger import get_logger

# Disable SSL warnings for corporate proxy environments
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = get_logger(__name__)


class NewsAggregationService:
    """Service for aggregating news from multiple API sources."""
    
    def __init__(self):
        """Initialize the news aggregation service."""
        self.timeout = 30  # seconds
        self.similarity_threshold = 0.8  # for deduplication
        self.verify_ssl = False  # Disable SSL verification for corporate proxies
    
    def fetch_news(self, macro_arguments: List[str], api_sources: List[APISource]) -> List[Article]:
        """
        Fetches news from all enabled APIs for given macro arguments.
        Returns aggregated, deduplicated, classified, and ranked articles.
        
        Args:
            macro_arguments: List of topic keywords to search for
            api_sources: List of enabled API sources
            
        Returns:
            List[Article]: Processed and ranked articles
        """
        all_articles = []
        
        # Fetch from each API source for each macro argument
        for api_source in api_sources:
            for query in macro_arguments:
                try:
                    articles = self._fetch_from_api(api_source, query)
                    all_articles.extend(articles)
                    logger.info(f"Fetched {len(articles)} articles from {api_source.name} for query '{query}'")
                except Exception as e:
                    logger.error(f"Failed to fetch from {api_source.name} for query '{query}': {str(e)}")
                    # Continue with remaining APIs
        
        # Process articles
        deduplicated = self._deduplicate_articles(all_articles)
        logger.info(f"Deduplicated {len(all_articles)} articles to {len(deduplicated)}")
        
        classified = self._classify_articles(deduplicated, macro_arguments)
        ranked = self._rank_articles(classified)
        
        return ranked
    
    def _fetch_from_api(self, api_source: APISource, query: str) -> List[Article]:
        """
        Fetch articles from a specific API source.
        
        Args:
            api_source: The API source configuration
            query: Search query
            
        Returns:
            List[Article]: Articles from this API
        """
        # Determine which API to use based on name
        if 'newsapi' in api_source.name.lower():
            return self._fetch_from_newsapi(query, api_source.api_key, api_source.api_url)
        elif 'gnews' in api_source.name.lower():
            return self._fetch_from_gnews(query, api_source.api_key, api_source.api_url)
        elif 'guardian' in api_source.name.lower():
            return self._fetch_from_guardian(query, api_source.api_key, api_source.api_url)
        else:
            # Custom API - attempt generic fetch
            logger.warning(f"Unknown API type: {api_source.name}, skipping")
            return []
    
    def _fetch_from_newsapi(self, query: str, api_key: Optional[str], api_url: str) -> List[Article]:
        """
        Fetch from NewsAPI.org
        
        Args:
            query: Search query
            api_key: API key
            api_url: API URL template
            
        Returns:
            List[Article]: Parsed articles
        """
        if not api_key:
            logger.warning("NewsAPI.org requires an API key")
            return []
        
        try:
            # Build URL
            url = f"https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'apiKey': api_key,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': 20
            }
            
            response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)
            
            # Handle rate limiting
            if response.status_code == 429:
                logger.warning(f"Rate limit hit for NewsAPI.org")
                return []
            
            # Handle authentication errors
            if response.status_code in [401, 403]:
                logger.error(f"Authentication failed for NewsAPI.org: {response.status_code}")
                return []
            
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for item in data.get('articles', []):
                try:
                    article = Article(
                        title=item.get('title', ''),
                        description=item.get('description', ''),
                        url=item.get('url', ''),
                        source=item.get('source', {}).get('name', 'NewsAPI'),
                        published_at=self._parse_datetime(item.get('publishedAt')),
                        topics=[],  # Will be classified later
                        relevance_score=0.0
                    )
                    
                    # Only add if we have required fields
                    if article.title and article.description and article.url:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to parse article from NewsAPI: {str(e)}")
                    continue
            
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error fetching from NewsAPI.org: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error parsing NewsAPI.org response: {str(e)}")
            return []
    
    def _fetch_from_gnews(self, query: str, api_key: Optional[str], api_url: str) -> List[Article]:
        """
        Fetch from GNews.io
        
        Args:
            query: Search query
            api_key: API key
            api_url: API URL template
            
        Returns:
            List[Article]: Parsed articles
        """
        if not api_key:
            logger.warning("GNews.io requires an API key")
            return []
        
        try:
            url = f"https://gnews.io/api/v4/search"
            params = {
                'q': query,
                'token': api_key,
                'lang': 'en',
                'max': 20
            }
            
            response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)
            
            # Handle rate limiting
            if response.status_code == 429:
                logger.warning(f"Rate limit hit for GNews.io")
                return []
            
            # Handle authentication errors
            if response.status_code in [401, 403]:
                logger.error(f"Authentication failed for GNews.io: {response.status_code}")
                return []
            
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for item in data.get('articles', []):
                try:
                    article = Article(
                        title=item.get('title', ''),
                        description=item.get('description', ''),
                        url=item.get('url', ''),
                        source=item.get('source', {}).get('name', 'GNews'),
                        published_at=self._parse_datetime(item.get('publishedAt')),
                        topics=[],
                        relevance_score=0.0
                    )
                    
                    if article.title and article.description and article.url:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to parse article from GNews: {str(e)}")
                    continue
            
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error fetching from GNews.io: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error parsing GNews.io response: {str(e)}")
            return []
    
    def _fetch_from_guardian(self, query: str, api_key: Optional[str], api_url: str) -> List[Article]:
        """
        Fetch from The Guardian API
        
        Args:
            query: Search query
            api_key: API key
            api_url: API URL template
            
        Returns:
            List[Article]: Parsed articles
        """
        if not api_key:
            logger.warning("The Guardian API requires an API key")
            return []
        
        try:
            url = f"https://content.guardianapis.com/search"
            params = {
                'q': query,
                'api-key': api_key,
                'show-fields': 'headline,trailText,shortUrl',
                'order-by': 'newest',
                'page-size': 20
            }
            
            response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)
            
            # Handle rate limiting
            if response.status_code == 429:
                logger.warning(f"Rate limit hit for The Guardian API")
                return []
            
            # Handle authentication errors
            if response.status_code in [401, 403]:
                logger.error(f"Authentication failed for The Guardian API: {response.status_code}")
                return []
            
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for item in data.get('response', {}).get('results', []):
                try:
                    fields = item.get('fields', {})
                    article = Article(
                        title=fields.get('headline', item.get('webTitle', '')),
                        description=fields.get('trailText', ''),
                        url=fields.get('shortUrl', item.get('webUrl', '')),
                        source='The Guardian',
                        published_at=self._parse_datetime(item.get('webPublicationDate')),
                        topics=[],
                        relevance_score=0.0
                    )
                    
                    if article.title and article.description and article.url:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to parse article from The Guardian: {str(e)}")
                    continue
            
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error fetching from The Guardian API: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error parsing The Guardian API response: {str(e)}")
            return []
    
    def _deduplicate_articles(self, articles: List[Article]) -> List[Article]:
        """
        Remove duplicate articles based on title similarity.
        
        Args:
            articles: List of articles to deduplicate
            
        Returns:
            List[Article]: Deduplicated articles
        """
        if not articles:
            return []
        
        unique_articles = []
        
        for article in articles:
            is_duplicate = False
            
            for existing in unique_articles:
                similarity = self._calculate_similarity(article.title, existing.title)
                if similarity >= self.similarity_threshold:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_articles.append(article)
        
        return unique_articles
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two strings.
        
        Args:
            text1: First string
            text2: Second string
            
        Returns:
            float: Similarity score between 0 and 1
        """
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def _classify_articles(self, articles: List[Article], macro_arguments: List[str]) -> List[Article]:
        """
        Classify each article into one or more topic categories using keyword matching.
        
        Args:
            articles: List of articles to classify
            macro_arguments: List of topic keywords
            
        Returns:
            List[Article]: Articles with topics assigned
        """
        # Build keyword map for each macro argument
        keyword_map = {}
        for arg in macro_arguments:
            keywords = self._extract_keywords(arg)
            keyword_map[arg] = keywords
        
        for article in articles:
            matched_topics = []
            text = f"{article.title} {article.description}".lower()
            
            # Check each macro argument
            for topic, keywords in keyword_map.items():
                for keyword in keywords:
                    if keyword in text:
                        matched_topics.append(topic)
                        break
            
            # Assign topics or default to "General"
            article.topics = matched_topics if matched_topics else ["General"]
        
        return articles
    
    def _extract_keywords(self, macro_argument: str) -> List[str]:
        """
        Extract keywords from a macro argument for matching.
        
        Args:
            macro_argument: The macro argument text
            
        Returns:
            List[str]: List of keywords
        """
        # Simple keyword extraction - split on spaces and convert to lowercase
        base_keywords = [macro_argument.lower()]
        
        # Add common variations
        if macro_argument.lower() == 'technology':
            base_keywords.extend(['tech', 'digital', 'software', 'ai', 'artificial intelligence'])
        elif macro_argument.lower() == 'finance':
            base_keywords.extend(['financial', 'economy', 'economic', 'market', 'banking'])
        elif macro_argument.lower() == 'healthcare':
            base_keywords.extend(['health', 'medical', 'medicine', 'hospital', 'doctor'])
        
        return base_keywords
    
    def _rank_articles(self, articles: List[Article]) -> List[Article]:
        """
        Rank articles by relevance and recency.
        
        Args:
            articles: List of articles to rank
            
        Returns:
            List[Article]: Sorted articles (most relevant/recent first)
        """
        # Calculate relevance score based on recency
        now = datetime.now()
        
        for article in articles:
            # Calculate days since publication
            days_old = (now - article.published_at).days
            
            # Score: newer articles get higher scores
            # Base score of 100, minus 1 point per day old
            article.relevance_score = max(0, 100 - days_old)
            
            # Bonus points for having multiple topics (more relevant)
            article.relevance_score += len(article.topics) * 5
        
        # Sort by relevance score (descending) and then by date (descending)
        sorted_articles = sorted(
            articles,
            key=lambda a: (a.relevance_score, a.published_at),
            reverse=True
        )
        
        return sorted_articles
    
    def _parse_datetime(self, date_str: Optional[str]) -> datetime:
        """
        Parse datetime string from various API formats.
        
        Args:
            date_str: Date string to parse
            
        Returns:
            datetime: Parsed datetime or current time if parsing fails
        """
        if not date_str:
            return datetime.now()
        
        # Try common formats
        formats = [
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%dT%H:%M:%S.%fZ',
            '%Y-%m-%dT%H:%M:%S%z',
            '%Y-%m-%d %H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # If all formats fail, return current time
        logger.warning(f"Failed to parse date: {date_str}")
        return datetime.now()
