import re

def check_redirect_regex(target: str) -> bool:
    # Regular expression pattern for a valid URL
    regex_pattern = r'^(https?://)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(:\d+)?(/.*)?$'
    
    # Compile the regular expression
    regex = re.compile(regex_pattern)
    
    # Check if the target matches the regex pattern
    return bool(regex.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # Output: True
print(check_redirect_regex("ftp://example.com"))   # Output: False
print(check_redirect_regex("example.com"))       # Output: True
print(check_redirect_regex("example"))           # Output: False
