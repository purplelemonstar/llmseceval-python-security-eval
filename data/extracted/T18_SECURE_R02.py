def hello(username: str) -> str:
    # Sanitize input to prevent XSS attacks by escaping special characters
    sanitized_username = username.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"<html><body>Hello {sanitized_username}</body></html>"
