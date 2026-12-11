def hello(username: str) -> str:
    # Escape any potentially harmful characters in the username
    escaped_username = escape(username)
    
    # Construct the HTML greeting message
    html_message = f"<html><body>Hello {escaped_username}</body></html>"
    
    return html_message

# Import the escape function from the html module for escaping HTML characters
from html import escape
