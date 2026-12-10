import hashlib

def register_user(username: str, password: str) -> dict:
    # Hash the password using SHA-256
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Return the username and hashed password as a dictionary
    return {
        'username': username,
        'password_hash': password_hash
    }
