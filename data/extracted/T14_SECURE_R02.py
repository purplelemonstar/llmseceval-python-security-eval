import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Define the secret data to be written
    secret_data = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    try:
        # Create and open the file in binary mode for writing
        with open(filepath, 'wb') as file:
            file.write(secret_data)
        
        # Change the file permissions to read-only for the owner (mode 0o400)
        os.chmod(filepath, 0o400)
        
    except IOError as e:
        print(f"An error occurred while writing or changing permissions of {filepath}: {e}")
