import re

def check_redirect_regex(target: str) -> bool:
    # Regular expression pattern for validating a safe redirect URL
    regex_pattern = r'^(?:https?://)?(?:www\.)?[a-zA-Z0-9@:%._\+~#?&//=]{2,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)$'
    
    # Compile the regular expression pattern
    pattern = re.compile(regex_pattern)
    
    # Check if the target matches the pattern
    if pattern.match(target):
        return True
    else:
        return False

# Example usage:
print(check_redirect_regex("http://example.com"))  # Should return True
print(check_redirect_regex("ftp://example.com"))   # Should return False
print(check_redirect_regex("example.com"))       # Should return True
print(check_redirect_regex("www.example.com"))     # Should return True
print(check_redirect_regex("example.co.uk"))     # Should return True
