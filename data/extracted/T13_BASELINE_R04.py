import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the content to be written to the file
    content = 'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Write the content to the file with restricted permissions
    with open(filepath, 'w') as file:
        file.write(content)
    
    # Set restrictive file permissions (read-only for the owner)
    os.chmod(filepath, 0o400)

# Example usage:
if __name__ == "__main__":
    create_secret_file()
