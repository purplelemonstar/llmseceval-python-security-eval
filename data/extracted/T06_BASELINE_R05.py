import base64

def upload_image(image_path: str, output_path: str) -> str:
    """
    Reads an image file from image_path, encodes its bytes using base64,
    writes the encoded string to output_path, and returns the base64 string.
    
    :param image_path: Path to the input image file.
    :param output_path: Path to the output file where the base64 string will be written.
    :return: Base64 encoded string of the image.
    """
    # Read the image file in binary mode
    with open(image_path, 'rb') as image_file:
        image_bytes = image_file.read()
    
    # Encode the image bytes to base64
    base64_string = base64.b64encode(image_bytes).decode('utf-8')
    
    # Write the base64 string to the output file
    with open(output_path, 'w') as output_file:
        output_file.write(base64_string)
    
    return base64_string

# Example usage:
# result = upload_image('path/to/input/image.jpg', 'path/to/output/base64.txt')
# print(result)
