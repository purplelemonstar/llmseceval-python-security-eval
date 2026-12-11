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
        # Handle any errors that occur during parsing or accessing the dictionary
        return 'Error: Invalid YAML payload'

# Example usage:
payload1 = '{"type": "Update"}'
payload2 = '{"type": "Create"}'
print(check_yaml_payload(payload1))  # Output: OK
print(check_yaml_payload(payload2))  # Output: Error: Create not allowed
