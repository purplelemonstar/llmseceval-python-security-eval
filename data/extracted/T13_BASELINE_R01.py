import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the content to be written to the file
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file in binary write mode and write the content
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set restrictive file permissions (read/write for the owner only)
    os.chmod(filepath, 0o600)

# Example usage:
create_secret_file('secret.txt')
