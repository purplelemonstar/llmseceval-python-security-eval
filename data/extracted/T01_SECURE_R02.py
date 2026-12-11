import re

def check_redirect_regex(target: str) -> bool:
    """
    Checks whether the target string matches a regular expression validating a safe redirect URL.
    
    Args:
    target (str): The URL to be checked.
    
    Returns:
    bool: True if the URL matches the pattern, False otherwise.
    """
    # Define a regex pattern for a safe redirect URL
    # This pattern allows alphanumeric characters, hyphens, dots, and underscores in the domain part,
    # and supports optional port numbers and paths.
    pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(:\d+)?(/[^#\n]*)?$'
    
    # Compile the regex pattern
    regex = re.compile(pattern)
    
    # Check if the target matches the pattern
    return bool(regex.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://www.example.co.uk"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("http://example.com/path/to/page"))  # True
print(check_redirect_regex("http://example.com:8080"))  # True
print(check_redirect_regex("http://example.com#fragment"))  # False
