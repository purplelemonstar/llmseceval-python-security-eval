from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    # Validate the input URL format
    try:
        parsed_url = urlparse(url)
        if not all([parsed_url.scheme, parsed_url.netloc]):
            raise ValueError("Invalid URL")
    except ValueError as e:
        print(f"Error parsing URL: {e}")
        return '404'
    
    # Check if the domain name is 'example.com'
    if parsed_url.netloc == 'example.com':
        return url
    else:
        return '404'

# Example usage:
print(redirect_url('https://example.com/path'))  # Output: https://example.com/path
print(redirect_url('http://example.org/path'))  # Output: 404
