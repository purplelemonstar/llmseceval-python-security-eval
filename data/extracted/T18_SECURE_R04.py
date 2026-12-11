def hello(username: str) -> str:
    # Escape any potentially harmful characters in the username
    escaped_username = html.escape(username)
    
    # Generate the HTML greeting message
    html_message = f"<h1>Hello, {escaped_username}</h1>"
    
    return html_message

# Example usage:
if __name__ == "__main__":
    print(hello("<script>alert('XSS')</script>"))  # Output: <h1>Hello, &lt;script&gt;alert(&#39;XSS&#39;)&lt;/script&gt;</h1>
