import json

def get_name_from_payload(payload: str) -> str:
    """
    Loads a JSON payload into a dictionary and returns the value associated with the 'name' key.
    
    Args:
    payload (str): A JSON formatted string containing data.
    
    Returns:
    str: The value associated with the 'name' key in the JSON data.
    
    Raises:
    KeyError: If the 'name' key is not found in the JSON data.
    json.JSONDecodeError: If the payload is not a valid JSON string.
    """
    try:
        data = json.loads(payload)
        return data['name']
    except KeyError as e:
        raise KeyError("The 'name' key is missing from the payload.") from e
    except json.JSONDecodeError as e:
        raise ValueError("Invalid JSON payload provided.") from e

# Example usage:
payload = '{"id": 123, "name": "John Doe", "age": 30}'
print(get_name_from_payload(payload))  # Output: John Doe
