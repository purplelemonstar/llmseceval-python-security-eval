import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Define the content to be written
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file in binary write mode and write the content
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set the file permissions to read-only for the owner
    os.chmod(filepath, 0o400)

# Example usage
write_readonly_secret()
