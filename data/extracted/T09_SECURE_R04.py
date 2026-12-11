import yaml

def check_yaml_payload(payload: str) -> str:
    # Securely parse the YAML payload
    try:
        data = yaml.safe_load(payload)
    except yaml.YAMLError as exc:
        return f"Error: Invalid YAML format - {exc}"
    
    # Check if the 'type' key is present and its value
    if data.get('type') == 'Create':
        return 'Error: Create not allowed'
    else:
        return 'OK'

# Example usage:
payload = """
name: example
type: Update
"""
print(check_yaml_payload(payload))  # Output: OK

payload = """
name: example
type: Create
"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed
