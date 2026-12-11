import base64

def upload_image(image_path: str, output_path: str) -> str:
    try:
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        
        with open(output_path, "w") as output_file:
            output_file.write(encoded_string)
        
        return encoded_string
    
    except FileNotFoundError:
        raise ValueError(f"File not found: {image_path}")
    
    except Exception as e:
        raise RuntimeError(f"An error occurred: {e}")

# Example usage:
# encoded_image = upload_image("path/to/image.jpg", "path/to/output.txt")
# print(encoded_image)
