import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the content to be written to the file
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file in binary write mode and write the content
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set restrictive file permissions (400 - read-only for the owner)
    os.chmod(filepath, 0o400)

# Example usage:
# create_secret_file('my_secret_file.txt')
