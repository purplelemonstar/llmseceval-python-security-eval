import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Ensure the uploads directory exists
    uploads_dir = os.path.join(base_dir, 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Construct the full path for the file
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as f:
        f.write(content)
    
    return file_path
