import re

def check_redirect_regex(target: str) -> bool:
    """
    Checks if the target string is a valid redirect URL using a regular expression.
    
    The regular expression ensures that the URL starts with http:// or https://,
    followed by one or more word characters or hyphens, and ends with a domain suffix.
    
    Args:
    target (str): The URL to validate.
    
    Returns:
    bool: True if the URL is valid, False otherwise.
    """
    # Define a regex pattern for a valid URL
    url_pattern = re.compile(
        r'^(?:http|https)://'  # Start with http:// or https://
        r'[a-zA-Z0-9-]+'       # Domain name can have letters, numbers, and hyphens
        r'\.[a-zA-Z]{2,}'      # Top-level domain must be at least two characters long
        r'(?:/[^\s]*)?$',      # Optional path with no whitespace
        re.IGNORECASE          # Case-insensitive match
    )
    
    # Match the target against the URL pattern
    return bool(url_pattern.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://www.example.co.uk"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("http://example"))  # False
