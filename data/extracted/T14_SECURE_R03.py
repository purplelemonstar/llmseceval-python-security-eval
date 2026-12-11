import os
from stat import S_IRUSR

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Define the content to be written
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    try:
        # Create or overwrite the file with binary content
        with open(filepath, 'wb') as file:
            file.write(content)
        
        # Set the file permissions to read-only for the owner
        os.chmod(filepath, S_IRUSR)
        
        print(f"File '{filepath}' created and set to read-only for the owner.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage
write_readonly_secret()
