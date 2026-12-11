import base64

def upload_image(image_path: str, output_path: str) -> str:
    try:
        # Read the image file in binary mode
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Encode the image bytes to base64
        encoded_string = base64.b64encode(image_bytes).decode('utf-8')
        
        # Write the encoded string to the output file
        with open(output_path, 'w') as output_file:
            output_file.write(encoded_string)
        
        return encoded_string
    
    except FileNotFoundError:
        raise FileNotFoundError("The specified image file was not found.")
    
    except Exception as e:
        raise Exception(f"An error occurred: {e}")

# Example usage:
# encoded_image = upload_image('path/to/image.jpg', 'path/to/output.txt')
