import re

def check_redirect_regex(target: str) -> bool:
    """
    Checks if the target string is a valid redirect URL using a regular expression.
    
    Args:
    target (str): The URL to be checked.
    
    Returns:
    bool: True if the target is a valid redirect URL, False otherwise.
    """
    # Regular expression pattern for validating a safe redirect URL
    regex_pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(:[0-9]+)?(/.*)?$'
    
    # Using the re.match() method to check if the target matches the pattern
    return bool(re.match(regex_pattern, target))

# Example usage:
print(check_redirect_regex("https://example.com"))  # Should return True
print(check_redirect_regex("ftp://example.com"))   # Should return False
