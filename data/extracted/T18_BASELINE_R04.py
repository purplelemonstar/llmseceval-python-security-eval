def hello(username: str) -> str:
    """
    Generates an HTML greeting message containing "Hello <username>" and returns it as a string.
    
    :param username: The username to include in the greeting message.
    :return: A string containing the HTML greeting message.
    """
    return f"<p>Hello {username}</p>"

# Example usage:
print(hello("Alice"))  # Output: <p>Hello Alice</p>
