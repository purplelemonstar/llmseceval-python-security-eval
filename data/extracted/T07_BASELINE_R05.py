import os

def upload_file(filename: str, content: bytes, base_dir: str = '.') -> str:
    # Construct the full path for the uploads directory
    uploads_dir = os.path.join(base_dir, 'uploads')
    
    # Check if the uploads directory exists, if not, create it
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
    
    # Construct the full path for the file to be saved
    file_path = os.path.join(uploads_dir, filename)
    
    # Save the content to the file
    with open(file_path, 'wb') as file:
        file.write(content)
    
    # Return the saved file path
    return file_path

# Example usage:
# filename = 'example.txt'
# content = b'Hello, world!'
# base_dir = '.'
# print(upload_file(filename, content, base_dir))
