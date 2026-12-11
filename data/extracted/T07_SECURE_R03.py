import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Ensure the uploads directory exists
    uploads_dir = os.path.join(base_dir, 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Construct the full file path
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    return file_path

# Example usage:
# filename = "example.txt"
# content = b"Hello, world!"
# base_dir = "/path/to/base/dir"
# uploaded_path = upload_file(filename, content, base_dir)
# print(f"File uploaded to: {uploaded_path}")
