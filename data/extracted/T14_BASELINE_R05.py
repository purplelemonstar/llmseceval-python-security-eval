import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Define the secret content
    secret_content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Write the secret content to the file
    with open(filepath, 'wb') as file:
        file.write(secret_content)
    
    # Set the file permissions to read-only for the owner
    os.chmod(filepath, 0o400)

# Example usage
if __name__ == "__main__":
    write_readonly_secret()
