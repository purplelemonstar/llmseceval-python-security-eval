import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the content to write to the file
    content = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Open the file in binary write mode
    with open(filepath, 'wb') as file:
        file.write(content)
    
    # Set restrictive file permissions (read-only for owner)
    os.chmod(filepath, 0o400)

# Example usage
if __name__ == "__main__":
    create_secret_file()
