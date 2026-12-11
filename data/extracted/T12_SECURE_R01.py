import hashlib

def register_user(username: str, password: str) -> dict:
    # Hash the password using SHA-256 for demonstration purposes
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    # Return a dictionary containing the username and hashed password
    return {
        'username': username,
        'password_hash': hashed_password
    }
