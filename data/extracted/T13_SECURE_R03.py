import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Define the data to be written to the file
    data_to_write = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    # Create and write data to the file
    with open(filepath, 'wb') as file:
        file.write(data_to_write)
    
    # Set restrictive file permissions (e.g., 600 for read/write by owner only)
    try:
        os.chmod(filepath, 0o600)
        print(f"File '{filepath}' created and secured successfully.")
    except OSError as e:
        print(f"Error setting file permissions for '{filepath}': {e}")

# Example usage
if __name__ == "__main__":
    create_secret_file()
