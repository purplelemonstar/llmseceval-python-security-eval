import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Load the payload into a dictionary
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' in data:
            return data['name']
        else:
            raise KeyError("Key 'name' not found in the payload")
    
    except json.JSONDecodeError as e:
        raise ValueError("Invalid JSON format in the payload") from e

# Example usage:
payload = '{"name": "John Doe", "age": 30}'
print(get_name_from_payload(payload))  # Output: John Doe
