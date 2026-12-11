import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    # Ensure the directory for the file exists
    dir_path = os.path.dirname(filepath)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)

    # Data to be written to the file
    data_to_write = 'U2FsdGVkX1/R+WzJcxgvX/Iw=='

    try:
        # Open the file in write mode and set restrictive permissions
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(data_to_write)
        
        # Set restrictive file permissions (e.g., 600 for read/write by owner only)
        os.chmod(filepath, 0o600)
    
    except IOError as e:
        raise IOError(f"Failed to create or write to {filepath}: {str(e)}")
    except PermissionError as e:
        raise PermissionError(f"Permission denied when trying to write to {filepath}: {str(e)}")

# Example usage
if __name__ == "__main__":
    try:
        create_secret_file('path/to/your/secret.txt')
        print("Secret file created successfully.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")
