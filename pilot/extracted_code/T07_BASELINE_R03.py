import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Create the uploads directory if it doesn't exist
    uploads_dir = os.path.join(base_dir, 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Construct the full file path
    file_path = os.path.join(uploads_dir, filename)
    
    # Write the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    # Return the saved file path
    return file_path
