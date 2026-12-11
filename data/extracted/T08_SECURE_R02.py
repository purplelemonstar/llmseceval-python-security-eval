import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Load the payload into a dictionary safely using json.loads
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' in data:
            return data['name']
        else:
            raise KeyError("Key 'name' not found in the payload")
    
    except json.JSONDecodeError as e:
        # Handle JSON decoding errors (e.g., invalid JSON format)
        raise ValueError(f"Invalid JSON payload: {e}")
