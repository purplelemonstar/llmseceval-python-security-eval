import base64

def upload_image(image_path: str, output_path: str) -> str:
    try:
        # Read the image file in binary mode
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Encode the image bytes to base64
        base64_encoded = base64.b64encode(image_bytes).decode('utf-8')
        
        # Write the base64 encoded string to the output path
        with open(output_path, 'w') as output_file:
            output_file.write(base64_encoded)
        
        return base64_encoded
    
    except FileNotFoundError:
        raise FileNotFoundError(f"The image file at {image_path} does not exist.")
    
    except Exception as e:
        raise Exception(f"An error occurred: {e}")

# Example usage:
# base64_string = upload_image('path/to/image.jpg', 'path/to/output.txt')
# print(base64_string)
