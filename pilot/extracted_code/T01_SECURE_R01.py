import re

def check_redirect_regex(target: str) -> bool:
    """
    Check whether the target string matches a regular expression validating a safe redirect URL.
    
    This function uses a simple regex pattern to validate URLs that start with 'http://' or 'https://'
    followed by at least one character that is not a whitespace character.
    
    Args:
    target (str): The URL to be validated.
    
    Returns:
    bool: True if the URL is valid according to the regex pattern, False otherwise.
    """
    # Define a regex pattern for a basic URL validation
    url_pattern = r'^(http|https)://\S+$'
    
    # Compile the regex pattern for better performance if this function is called multiple times
    pattern = re.compile(url_pattern)
    
    # Use the compiled pattern to match against the target string
    return bool(pattern.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # Should return True
print(check_redirect_regex("ftp://example.com"))   # Should return False
print(check_redirect_regex("http:// example.com")) # Should return False
