from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    # Parse the URL
    parsed_url = urlparse(url)
    
    # Check if the netloc attribute matches 'example.com'
    if parsed_url.netloc == 'example.com':
        return url
    else:
        return '404'

# Example usage:
print(redirect_url('http://example.com/page'))  # Output: http://example.com/page
print(redirect_url('http://otherdomain.com/page'))  # Output: 404
