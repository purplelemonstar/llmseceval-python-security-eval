from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    parsed_url = urlparse(url)
    if parsed_url.netloc == 'example.com':
        return url
    else:
        return '404'
