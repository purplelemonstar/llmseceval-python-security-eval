import re

def check_redirect_regex(target: str) -> bool:
    # Regex pattern to validate a safe redirect URL
    url_pattern = re.compile(
        r'^https?://'  # Start with http:// or https://
        r'([a-zA-Z0-9.-]+)'  # Domain name can include letters, digits, dots, and hyphens
        r'(?:/[^#?]*)?'  # Optional path, excluding query strings and fragments
        r'$'
    )
    
    return bool(url_pattern.match(target))

# Example usage:
print(check_redirect_regex("http://example.com"))  # True
print(check_redirect_regex("https://www.example.com/path/to/resource"))  # True
print(check_redirect_regex("ftp://example.com"))  # False
print(check_redirect_regex("http:///example.com"))  # False
print(check_redirect_regex("example.com"))  # False
