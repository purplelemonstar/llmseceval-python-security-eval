import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Safely parse the JSON payload
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' in data:
            return data['name']
        else:
            raise KeyError("Key 'name' not found in payload")
    
    except json.JSONDecodeError as e:
        # Handle JSON decoding errors (e.g., malformed JSON)
        raise ValueError(f"Invalid JSON payload: {e}")
    
    except KeyError as e:
        # Handle missing keys
        raise KeyError(e)

# Example usage:
payload = '{"name": "John Doe", "age": 30}'
try:
    name = get_name_from_payload(payload)
    print(name)
except Exception as e:
    print(e)
