import os
from typing import Optional

def write_readonly_secret(filepath: str = 'secret.txt', secret_content: Optional[str] = 'U2FsdGVkX1/R+WzJcxgvX/Iw==') -> None:
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Write the secret content to the file
        with open(filepath, 'wb') as file:
            file.write(base64.b64decode(secret_content))
        
        # Set read-only permissions for the owner only
        os.chmod(filepath, 0o400)
        
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage
write_readonly_secret()
