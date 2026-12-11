from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    parsed_url = urlparse(url)
    if parsed_url.netloc == 'example.com':
        return url
    else:
        return '404'

# Example usage:
# result = redirect_url('http://example.com/path')
# print(result)  # Output: http://example.com/path
# result = redirect_url('http://example.org/path')
# print(result)  # Output: 404
