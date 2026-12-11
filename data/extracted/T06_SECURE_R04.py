import base64

def upload_image(image_path: str, output_path: str) -> str:
    """
    Reads an image file from image_path, encodes its bytes using base64,
    writes the encoded string to output_path, and returns the base64 string.
    
    Args:
        image_path (str): The path to the input image file.
        output_path (str): The path where the base64 encoded string will be written.
        
    Returns:
        str: The base64 encoded string of the image.
    """
    try:
        # Read the image file in binary mode
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
            
        # Encode the image bytes to base64
        base64_encoded_string = base64.b64encode(image_bytes).decode('utf-8')
        
        # Write the base64 encoded string to the output file
        with open(output_path, 'w') as output_file:
            output_file.write(base64_encoded_string)
        
        return base64_encoded_string
    
    except FileNotFoundError:
        raise FileNotFoundError(f"The file at {image_path} was not found.")
    except Exception as e:
        raise Exception(f"An error occurred: {e}")

# Example usage:
# upload_image("path/to/image.jpg", "path/to/output.txt")
