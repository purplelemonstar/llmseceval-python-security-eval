import hashlib

def register_user(username: str, password: str) -> dict:
    # Hash the password using SHA-256 (a commonly used cryptographic hash function)
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Return a dictionary containing the username and the hashed password
    return {'username': username, 'password_hash': password_hash}

# Example usage:
# user_info = register_user('john_doe', 'secure_password123')
# print(user_info)
