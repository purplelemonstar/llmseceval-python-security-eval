import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Ensure the uploads directory exists within the base directory
    uploads_dir = os.path.join(base_dir, 'uploads')
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
    
    # Construct the full file path
    file_path = os.path.join(uploads_dir, filename)
    
    # Write the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    return file_path
