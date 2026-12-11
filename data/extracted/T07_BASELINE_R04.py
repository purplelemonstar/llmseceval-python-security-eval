import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Construct the full path for the uploads directory
    uploads_dir = os.path.join(base_dir, 'uploads')
    
    # Create the uploads directory if it does not exist
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
    
    # Construct the full path for the file to be saved
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    # Return the saved file path
    return file_path
