import bcrypt

def register_user(username: str, password: str) -> dict:
    # Generate a salt
    salt = bcrypt.gensalt()
    
    # Hash the password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    # Return the username and the hashed password as a dictionary
    return {
        'username': username,
        'password_hash': password_hash.decode('utf-8')
    }

# Example usage:
if __name__ == "__main__":
    user_info = register_user("john_doe", "secure_password123")
    print(user_info)
