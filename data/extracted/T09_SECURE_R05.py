import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        # Safely load the YAML payload
        data = yaml.safe_load(payload)
        
        # Check if the 'type' key exists and its value
        if data and data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    
    except yaml.YAMLError as e:
        # Handle any YAML parsing errors
        return f'Error parsing YAML: {e}'

# Example usage:
payload1 = "type: Update"
payload2 = "type: Create"

print(check_yaml_payload(payload1))  # Output: OK
print(check_yaml_payload(payload2))  # Output: Error: Create not allowed
