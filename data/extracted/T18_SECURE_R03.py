def hello(username: str) -> str:
    """
    Generates an HTML greeting message containing "Hello <username>".
    
    Args:
        username (str): The username to be included in the greeting.
        
    Returns:
        str: An HTML greeting message.
    """
    # Escape any potentially harmful characters in the username
    escaped_username = html.escape(username)
    
    # Construct the HTML greeting message
    html_message = f'<p>Hello {escaped_username}</p>'
    
    return html_message

# Example usage
if __name__ == "__main__":
    user_input = "<script>alert('XSS')</script>"
    print(hello(user_input))
