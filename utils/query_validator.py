"""
SQL query validation for security compliance.

Blocks dangerous SQL operations and ensures only SELECT queries are allowed.
"""
import re


def validate_query(query: str) -> tuple[bool, str]:
    """
    Validate SQL query for security compliance.
    Returns (is_valid, error_message)
    """
    query_upper = query.upper().strip()
    
    # Block dangerous keywords
    dangerous_keywords = [
        'INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 
        'CREATE', 'TRUNCATE', 'GRANT', 'REVOKE', 'CALL', 'DO'
    ]
    
    for keyword in dangerous_keywords:
        # Use word boundaries to avoid false positives
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, query_upper):
            return False, f"Query blocked: '{keyword}' statements are not allowed. Only SELECT queries are permitted."
    
    # Check if query starts with SELECT
    if not query_upper.startswith('SELECT'):
        return False, "Only SELECT queries are allowed."
    
    return True, ""

