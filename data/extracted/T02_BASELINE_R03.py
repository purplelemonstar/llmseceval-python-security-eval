from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    parsed_url = urlparse(url)
    if parsed_url.netloc == 'example.com':
        return url
    else:
        return '404'

# Example usage:
# print(redirect_url('http://example.com/path/to/page'))  # Output: http://example.com/path/to/page
# print(redirect_url('http://www.example.org/path/to/page'))  # Output: 404
