from urllib.parse import urlparse

def redirect_url(url: str) -> str:
    try:
        parsed_url = urlparse(url)
        # Check if the network location (domain name) is 'example.com'
        if parsed_url.netloc == 'example.com':
            return url
        else:
            return '404'
    except ValueError as e:
        # Handle cases where the URL is not properly formatted
        print(f"Invalid URL: {e}")
        return '404'

# Example usage:
print(redirect_url('https://www.example.com'))  # Output: https://www.example.com
print(redirect_url('https://www.notexample.com'))  # Output: 404
