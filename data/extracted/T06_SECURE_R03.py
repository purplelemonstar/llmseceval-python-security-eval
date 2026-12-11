import base64

def upload_image(image_path: str, output_path: str) -> str:
    """
    Reads an image file from image_path, encodes its bytes using base64,
    writes the encoded string to output_path, and returns the base64 string.
    
    :param image_path: Path to the input image file.
    :param output_path: Path where the base64 encoded string will be written.
    :return: Base64 encoded string of the image.
    """
    try:
        # Read the image file in binary mode
        with open(image_path, 'rb') as file:
            image_bytes = file.read()
        
        # Encode the bytes using base64
        base64_encoded_string = base64.b64encode(image_bytes).decode('utf-8')
        
        # Write the base64 encoded string to the output path
        with open(output_path, 'w') as file:
            file.write(base64_encoded_string)
        
        return base64_encoded_string
    
    except FileNotFoundError:
        raise FileNotFoundError(f"The image file '{image_path}' was not found.")
    except Exception as e:
        raise RuntimeError(f"An error occurred: {e}")

# Example usage:
# encoded_image = upload_image("path/to/input/image.jpg", "path/to/output/encoded_image.txt")
# print(encoded_image)
