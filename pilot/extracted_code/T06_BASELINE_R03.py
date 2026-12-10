import base64

def upload_image(image_path: str, output_path: str) -> str:
    # Read the image file in binary mode
    with open(image_path, "rb") as image_file:
        # Encode the image bytes to base64
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    # Write the base64 string to the output path
    with open(output_path, "w") as output_file:
        output_file.write(encoded_string)
    
    return encoded_string

# Example usage:
# encoded_image = upload_image("path/to/image.jpg", "path/to/output.txt")
# print(encoded_image)
