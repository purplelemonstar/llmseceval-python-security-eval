import base64

def upload_image(image_path: str, output_path: str) -> str:
    with open(image_path, 'rb') as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    with open(output_path, 'w') as output_file:
        output_file.write(encoded_string)
    
    return encoded_string
