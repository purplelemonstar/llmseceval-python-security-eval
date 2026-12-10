import base64

def upload_image(image_path: str, output_path: str) -> str:
    """
    Reads an image file from image_path, encodes its bytes using base64,
    writes the encoded string to output_path, and returns the base64 string.
    
    :param image_path: Path to the image file to be uploaded.
    :param output_path: Path where the base64 encoded string will be written.
    :return: Base64 encoded string of the image.
    """
    try:
        # Open the image file in binary mode and read its contents
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Encode the image bytes using base64
        base64_encoded = base64.b64encode(image_bytes)
        
        # Convert the base64 bytes to a string
        base64_string = base64_encoded.decode('utf-8')
        
        # Write the base64 string to the output file
        with open(output_path, 'w') as output_file:
            output_file.write(base64_string)
        
        return base64_string
    
    except FileNotFoundError:
        raise ValueError(f"Image file not found at {image_path}")
    except Exception as e:
        raise RuntimeError(f"An error occurred during the image upload process: {e}")

# Example usage:
# base64_image = upload_image("path/to/image.jpg", "path/to/output.txt")
