import re

def check_redirect_regex(target: str) -> bool:
    # Regular expression pattern for a safe redirect URL
    pattern = r'^https?://[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+(/[a-zA-Z0-9-_./]*)?$'
    
    # Check if the target matches the pattern
    return re.match(pattern, target) is not None

# Example usage:
print(check_redirect_regex("https://example.com"))  # True
print(check_redirect_regex("http://sub.example.co.uk/path/to/resource"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("https://example"))  # False
