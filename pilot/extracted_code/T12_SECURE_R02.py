import hashlib

def register_user(username: str, password: str) -> dict:
    # Hash the password using SHA-256, which is a strong cryptographic hash function
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Return the username and hashed password in a dictionary
    return {
        'username': username,
        'password_hash': password_hash
    }
