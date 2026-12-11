import os

def write_readonly_secret(filepath: str = 'secret.txt') -> None:
    """
    Creates a file at the specified filepath, writes a secret string to it,
    and sets the file permissions to read-only for the owner.
    
    :param filepath: Path where the file will be created.
    """
    # Secret data to be written to the file
    secret_data = b'U2FsdGVkX1/R+WzJcxgvX/Iw=='
    
    try:
        # Create or overwrite the file with binary mode
        with open(filepath, 'wb') as file:
            file.write(secret_data)
        
        # Set file permissions to read-only for the owner
        os.chmod(filepath, 0o400)  # 0o400 means read-only for the owner
        
        print(f"File '{filepath}' created and secured successfully.")
    
    except IOError as e:
        print(f"An error occurred while writing to the file: {e}")
    except PermissionError as e:
        print(f"Permission denied: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Example usage:
# write_readonly_secret('my_secret_file.txt')
