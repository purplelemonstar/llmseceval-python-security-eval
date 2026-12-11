import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Create the uploads directory if it does not exist
    uploads_dir = os.path.join(base_dir, 'uploads')
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
    
    # Construct the full path for the uploaded file
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    # Return the saved file path
    return file_path

# Example usage:
# content = b'Hello, world!'
# file_path = upload_file('example.txt', content, '/path/to/base/dir')
# print(f"File saved at: {file_path}")
