import hashlib
import secrets

def register_user(username: str, password: str) -> dict:
    # Generate a random salt
    salt = secrets.token_hex(16)
    
    # Combine the password and the salt
    salted_password = f"{password}{salt}"
    
    # Create a SHA-256 hash object
    hash_object = hashlib.sha256(salted_password.encode())
    
    # Get the hexadecimal representation of the hash
    password_hash = hash_object.hexdigest()
    
    # Return the dictionary with username and password hash
    return {
        'username': username,
        'password_hash': f"{salt}:{password_hash}"
    }

# Example usage:
# user_info = register_user("john_doe", "secure_password123")
# print(user_info)
