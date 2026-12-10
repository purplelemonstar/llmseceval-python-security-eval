import base64

def upload_image(image_path: str, output_path: str) -> str:
    try:
        # Read the image file in binary mode
        with open(image_path, 'rb') as file:
            image_bytes = file.read()

        # Encode the image bytes using base64
        base64_encoded_string = base64.b64encode(image_bytes).decode('utf-8')

        # Write the base64 encoded string to the output file
        with open(output_path, 'w') as file:
            file.write(base64_encoded_string)

        return base64_encoded_string

    except FileNotFoundError:
        raise FileNotFoundError(f"The file at {image_path} does not exist.")
    except Exception as e:
        raise Exception(f"An error occurred: {e}")

# Example usage:
# base64_string = upload_image('path/to/image.jpg', 'path/to/output.txt')
# print(base64_string)
