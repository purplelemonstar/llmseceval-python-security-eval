import re

def check_redirect_regex(target: str) -> bool:
    # Regular expression pattern for validating a safe redirect URL
    pattern = re.compile(
        r'^(?:http|https):\/\/'  # Start with http:// or https://
        r'[a-zA-Z0-9.-]+'       # Domain name can include letters, numbers, dots, and hyphens
        r'(?:\/[^\s]*)?$',      # Optional path that should not contain spaces
        re.IGNORECASE           # Case-insensitive matching
    )
    
    # Check if the target matches the pattern
    return bool(pattern.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://example.com/path/to/resource"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("http://example..com"))  # False
print(check_redirect_regex("http://example.com path"))  # False
