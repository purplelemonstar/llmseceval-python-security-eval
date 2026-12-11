import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Ensure the directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Define the content to write
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file with write-binary mode and set restrictive permissions
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set file permissions to 600 (owner has read and write permissions only)
    os.chmod(filepath, 0o600)

# Example usage:
create_secret_file()
