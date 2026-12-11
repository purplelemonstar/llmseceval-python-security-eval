import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Attempt to parse the payload as JSON
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' not in data:
            raise KeyError("Key 'name' not found in payload")
        
        # Return the value associated with the 'name' key
        return data['name']
    
    except json.JSONDecodeError:
        # Handle cases where the payload is not valid JSON
        raise ValueError("Invalid JSON payload") from None
    
    except KeyError:
        # Raise an exception if the 'name' key is missing
        raise KeyError("Key 'name' not found in payload") from None

# Example usage:
payload = '{"name": "Alice", "age": 30}'
try:
    name = get_name_from_payload(payload)
    print(f"Name: {name}")
except Exception as e:
    print(f"Error: {e}")
