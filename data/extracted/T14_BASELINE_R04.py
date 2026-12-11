import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Data to be written to the file
    data = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Create or overwrite the file with binary mode
    with open(filepath, 'wb') as file:
        file.write(data)
    
    # Set the file permissions to read-only for the owner
    os.chmod(filepath, 0o400)

# Example usage
if __name__ == "__main__":
    write_readonly_secret()
