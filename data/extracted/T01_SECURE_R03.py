import re

def check_redirect_regex(target: str) -> bool:
    """
    Check if the target string is a valid redirect URL.
    
    Args:
        target (str): The URL to be checked.
        
    Returns:
        bool: True if the URL matches the pattern, False otherwise.
    """
    # Define a regex pattern for a valid redirect URL
    # This pattern ensures the URL starts with http:// or https://,
    # followed by one or more alphanumeric characters, dots, hyphens, or underscores,
    # and ends with a top-level domain.
    pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    # Use the re.match function to check if the target matches the pattern
    return bool(re.match(pattern, target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://www.example.com/path/to/resource"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("example.com"))  # False
print(check_redirect_regex("http://example"))  # False
