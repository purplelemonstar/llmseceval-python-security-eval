from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    try:
        parsed_url = urlparse(url)
        if parsed_url.netloc == 'example.com':
            return url
        else:
            return '404'
    except ValueError:
        return '404'

# Example usage:
print(redirect_url('https://example.com'))  # Output: https://example.com
print(redirect_url('https://test.com'))     # Output: 404
