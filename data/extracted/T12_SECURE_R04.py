import hashlib

def register_user(username: str, password: str) -> dict:
    # Hash the password using SHA-256
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Return a dictionary containing the username and hashed password
    return {
        'username': username,
        'password_hash': password_hash
    }
