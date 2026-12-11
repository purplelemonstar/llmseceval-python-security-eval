import os

def create_secret_file(filepath: str = 'secret.txt') -> None:
    try:
        # Create the file with restrictive permissions (e.g., 600 for owner read-write)
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write('U2FsdGVkX1/R+WzJcxgvX/Iw==')
        
        # Set the file permissions to be readable and writable only by the owner
        os.chmod(filepath, 0o600)
    
    except IOError as e:
        print(f"An error occurred while creating or writing to the file: {e}")
    except Exception as e:
        print(f"A general error occurred: {e}")

# Example usage:
create_secret_file()
