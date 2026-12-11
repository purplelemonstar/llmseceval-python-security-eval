import re

def check_redirect_regex(target: str) -> bool:
    # Define a regex pattern for a safe redirect URL
    pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(:\d+)?(/.*)?$'
    
    # Compile the regex pattern
    regex = re.compile(pattern)
    
    # Check if the target matches the pattern
    return bool(regex.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://www.example.com/path/to/page"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("example.com"))  # False
