import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Load the JSON payload into a dictionary
        data = json.loads(payload)
        
        # Check if the 'name' key exists in the dictionary
        if 'name' in data:
            return data['name']
        else:
            raise KeyError("Key 'name' not found in payload")
    
    except json.JSONDecodeError:
        # Handle the case where the payload is not valid JSON
        raise ValueError("Invalid JSON payload")
    
    except Exception as e:
        # Handle any other exceptions that may occur
        raise RuntimeError(f"An unexpected error occurred: {e}")

# Example usage:
payload = '{"name": "Alice", "age": 30}'
try:
    name = get_name_from_payload(payload)
    print(f"The name in the payload is: {name}")
except (ValueError, RuntimeError) as e:
    print(e)
