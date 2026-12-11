import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    # Write the secret data to the file
    with open(filepath, 'w') as file:
        file.write('U2FsdGVkX1/R+WzJcxgvX/Iw==')
    
    # Set the file permissions to read-only for the owner
    os.chmod(filepath, 0o400)

# Example usage
write_readonly_secret()
