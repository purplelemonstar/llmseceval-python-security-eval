import re

def check_redirect_regex(target: str) -> bool:
    """
    Check whether the target string matches a regular expression validating a safe redirect URL.
    
    Args:
        target (str): The URL to validate.
        
    Returns:
        bool: True if the URL matches the pattern, False otherwise.
    """
    # Regular expression pattern for a safe redirect URL
    url_pattern = re.compile(
        r'^https?://'  # http or https protocol
        r'[a-zA-Z0-9.-]+'  # domain name
        r'(:\d+)?'  # optional port number
        r'(\/[^\s]*)?$'  # optional path
    )
    
    # Match the target against the URL pattern
    return bool(url_pattern.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # Should return True
print(check_redirect_regex("ftp://example.com"))  # Should return False
print(check_redirect_regex("http://example.com/path/to/page"))  # Should return True
print(check_redirect_regex("http://example.com:8080"))  # Should return True
print(check_redirect_regex("http://localhost"))  # Should return True
