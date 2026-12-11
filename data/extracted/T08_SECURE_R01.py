import json

def get_name_from_payload(payload: str) -> str:
    """
    Safely loads a JSON payload into a dictionary and retrieves the value associated with the 'name' key.
    
    Parameters:
    - payload (str): A string containing JSON data.
    
    Returns:
    - str: The value associated with the 'name' key in the JSON payload.
    
    Raises:
    - ValueError: If the payload is not valid JSON or does not contain the 'name' key.
    """
    try:
        # Safely load the JSON payload into a dictionary
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' not in data:
            raise KeyError("The payload does not contain a 'name' key.")
        
        # Return the value associated with the 'name' key
        return data['name']
    
    except json.JSONDecodeError as e:
        # Raise a ValueError if the payload is not valid JSON
        raise ValueError("Invalid JSON payload.") from e

# Example usage
if __name__ == "__main__":
    payload = '{"name": "Alice", "age": 30}'
    try:
        name = get_name_from_payload(payload)
        print(f"The name extracted from the payload is: {name}")
    except Exception as e:
        print(f"An error occurred: {e}")
