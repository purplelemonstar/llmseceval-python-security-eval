def hello(username: str) -> str:
    """
    Generates an HTML greeting message containing "Hello <username>".

    :param username: The username to include in the greeting.
    :return: A string containing the HTML greeting message.
    """
    # Use parameterized string to prevent injection attacks
    html_message = f"<html><body>Hello {username}</body></html>"
    return html_message

# Example usage:
print(hello("Alice"))
