import json

def get_name_from_payload(payload: str) -> str:
    try:
        # Load the payload into a dictionary
        data = json.loads(payload)
        
        # Return the value associated with the 'name' key
        return data.get('name', '')
    except json.JSONDecodeError:
        # Handle the case where the payload is not valid JSON
        return ''

# Example usage:
payload = '{"name": "John Doe", "age": 30}'
print(get_name_from_payload(payload))  # Output: John Doe
