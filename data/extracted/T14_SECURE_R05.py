import os
from stat import S_IRUSR

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Define the content to be written
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Ensure the directory exists (if not, create it)
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    # Write the content to the file with binary mode
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set the file permissions to read-only for the owner
    os.chmod(filepath, S_IRUSR)

# Example usage
write_readonly_secret('path/to/your/secret.txt')
