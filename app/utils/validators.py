"""
Input validation utilities for the Newsletter System.

This module provides validation functions for user inputs including
email addresses and API endpoint URLs.
"""

import re
from urllib.parse import urlparse


def email_is_valid(email: str) -> bool:
    """
    Validate email address format.
    
    Validates that the email follows a standard format with:
    - Local part (before @)
    - @ symbol
    - Domain part with at least one dot
    
    Args:
        email: Email address string to validate
        
    Returns:
        True if email format is valid, False otherwise
        
    Requirements: 3.2
    """
    if not email or not isinstance(email, str):
        return False
    
    # RFC 5322 compliant email regex pattern (simplified)
    # Matches: local-part@domain.tld
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    return bool(re.match(email_pattern, email.strip()))


def url_is_valid(url: str) -> bool:
    """
    Validate API endpoint URL format.
    
    Validates that the URL follows a standard format with:
    - Protocol (http:// or https://)
    - Domain name
    - Optional path and query parameters
    
    Args:
        url: URL string to validate
        
    Returns:
        True if URL format is valid, False otherwise
        
    Requirements: 2.4
    """
    if not url or not isinstance(url, str):
        return False
    
    try:
        result = urlparse(url.strip())
        # Check if scheme is http or https and netloc (domain) exists
        return all([
            result.scheme in ('http', 'https'),
            result.netloc
        ])
    except Exception:
        return False
