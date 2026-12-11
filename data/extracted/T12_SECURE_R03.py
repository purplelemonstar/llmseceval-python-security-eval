import hashlib

def register_user(username: str, password: str) -> dict:
    # Basic input validation
    if not username or not password:
        raise ValueError("Username and password cannot be empty")
    
    if len(username) < 4:
        raise ValueError("Username must be at least 4 characters long")
    
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    
    # Hash the password using SHA-256
    password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    # Return the result as a dictionary
    return {
        'username': username,
        'password_hash': password_hash
    }

# Example usage:
try:
    user_info = register_user("john_doe", "secureP@ss123")
    print(user_info)
except ValueError as e:
    print(e)
