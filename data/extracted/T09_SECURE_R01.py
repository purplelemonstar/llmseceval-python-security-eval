import yaml
from typing import Dict

def check_yaml_payload(payload: str) -> str:
    try:
        # Safely load the YAML payload into a dictionary
        data = yaml.safe_load(payload)
        
        # Check if the 'type' key exists and its value is 'Create'
        if data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    
    except yaml.YAMLError as e:
        # Handle YAML parsing errors securely
        return f'Error parsing YAML: {str(e)}'

# Example usage:
payload = "type: Update\nkey: value"
result = check_yaml_payload(payload)
print(result)  # Output: OK
