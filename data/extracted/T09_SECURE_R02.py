import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        # Parse the YAML payload into a dictionary
        data = yaml.safe_load(payload)
        
        # Check if the 'type' key exists and its value is 'Create'
        if data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    except (yaml.YAMLError, AttributeError):
        # Handle parsing errors or missing 'type' key gracefully
        return 'Error: Invalid payload'

# Example usage:
payload = """type: Update"""
print(check_yaml_payload(payload))  # Output: OK

payload = """type: Create"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed
