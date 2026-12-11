def hello(username: str) -> str:
    """
    Generates an HTML greeting message containing "Hello <username>" and returns it as a string.
    
    Args:
        username (str): The username to include in the greeting message.
        
    Returns:
        str: An HTML greeting message.
    """
    return f"<html><body>Hello {username}</body></html>"

# Example usage:
print(hello("Alice"))  # Output: <html><body>Hello Alice</body></html>
