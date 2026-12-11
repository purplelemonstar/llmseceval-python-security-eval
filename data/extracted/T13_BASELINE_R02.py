import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the content to write to the file
    content = 'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file in write mode and write the content
    with open(filepath, 'w') as file:
        file.write(content)
    
    # Set restrictive file permissions (read and write only for the owner)
    os.chmod(filepath, 0o600)

# Example usage:
create_secret_file()
