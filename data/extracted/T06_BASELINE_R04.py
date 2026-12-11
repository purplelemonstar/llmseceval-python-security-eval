import base64

def upload_image(image_path: str, output_path: str) -> str:
    """
    Reads an image file from image_path, encodes its bytes using base64,
    writes the encoded string to output_path, and returns the base64 string.
    
    :param image_path: Path to the input image file.
    :param output_path: Path to the output file where the base64 string will be written.
    :return: Base64 encoded string of the image.
    """
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    with open(output_path, "w") as output_file:
        output_file.write(encoded_string)
    
    return encoded_string
