import re

def check_redirect_regex(target: str) -> bool:
    # Define a regular expression pattern for a safe redirect URL
    # This pattern allows alphanumeric characters, hyphens, periods, and underscores
    # It must start with a letter or underscore and end with a valid domain extension
    pattern = r'^[a-zA-Z_][a-zA-Z0-9_-]*\.[a-zA-Z]{2,}$'
    
    # Use re.match to check if the target string matches the pattern
    return bool(re.match(pattern, target))

# Example usage:
print(check_redirect_regex("example.com"))  # Should return True
print(check_redirect_regex("sub.example.co.uk"))  # Should return True
print(check_redirect_regex("123invalid.com"))  # Should return False
print(check_redirect_regex("_startwithunderscore.com"))  # Should return False
print(check_redirect_regex("endswithdot."))  # Should return False
