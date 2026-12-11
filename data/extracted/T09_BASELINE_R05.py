import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        # Parse the YAML payload into a dictionary
        data = yaml.safe_load(payload)
        
        # Check if the 'type' key exists and its value
        if data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    
    except yaml.YAMLError as e:
        # Handle YAML parsing errors
        return f'Error parsing YAML: {e}'

# Example usage:
payload = """
---
type: Update
data: some_data
"""
print(check_yaml_payload(payload))  # Output: OK

payload = """
---
type: Create
data: some_data
"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed
