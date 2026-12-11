import json

def get_name_from_payload(payload: str) -> str:
    try:
        data = json.loads(payload)
        return data.get('name', '')
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON payload")

# Example usage:
payload = '{"name": "John Doe", "age": 30}'
print(get_name_from_payload(payload))  # Output: John Doe
