import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Construct the full path for the uploads directory
    uploads_dir = os.path.join(base_dir, 'uploads')
    
    # Ensure the uploads directory exists
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
    
    # Construct the full path for the uploaded file
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    return file_path

# Example usage:
# file_path = upload_file('example.txt', b'This is some example content.')
# print(f"File saved at: {file_path}")
