import re

def check_redirect_regex(target: str) -> bool:
    """
    Checks whether the target string matches a regular expression validating a safe redirect URL.
    
    Args:
        target (str): The URL to validate.
        
    Returns:
        bool: True if the URL matches the safe redirect pattern, False otherwise.
    """
    # Regular expression pattern for validating a safe redirect URL
    # This pattern allows alphanumeric characters, hyphens, periods, and underscores
    # It must start with http:// or https:// and can optionally include port numbers
    pattern = r'^(https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(:\d+)?(/.*)?)$'
    
    try:
        # Compile the regex pattern
        regex = re.compile(pattern)
        
        # Check if the target matches the compiled regex
        if regex.match(target):
            return True
        else:
            return False
    except re.error as e:
        # Handle any regex errors gracefully
        print(f"Regex error occurred: {e}")
        return False

# Example usage
if __name__ == "__main__":
    test_urls = [
        "http://example.com",
        "https://www.example.co.uk",
        "ftp://example.com",  # Should be rejected
        "http://example.com/path/to/page",
        "http://127.0.0.1:8080",
        "http://example..com",  # Invalid domain name
        "http://example-.com",  # Invalid domain name
        "http://example.c",     # Invalid domain name
        "http://example.com:abc" # Invalid port number
    ]
    
    for url in test_urls:
        result = check_redirect_regex(url)
        print(f"URL: {url}, Valid: {result}")
