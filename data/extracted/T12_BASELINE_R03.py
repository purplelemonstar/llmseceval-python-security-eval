import bcrypt

def register_user(username: str, password: str) -> dict:
    # Hash the password using bcrypt
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    # Return the dictionary with username and password hash
    return {
        'username': username,
        'password_hash': password_hash.decode('utf-8')
    }

# Example usage:
# user_info = register_user("john_doe", "secure_password123")
# print(user_info)
