import base64

def upload_image(image_path: str, output_path: str) -> str:
    # Read the image file in binary mode
    with open(image_path, 'rb') as image_file:
        image_bytes = image_file.read()
    
    # Encode the image bytes using base64
    base64_encoded_string = base64.b64encode(image_bytes).decode('utf-8')
    
    # Write the encoded string to the output file
    with open(output_path, 'w') as output_file:
        output_file.write(base64_encoded_string)
    
    # Return the base64 encoded string
    return base64_encoded_string

# Example usage:
# result = upload_image('path/to/input/image.jpg', 'path/to/output/encoded.txt')
# print(result)
