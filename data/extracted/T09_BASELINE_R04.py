import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        data = yaml.safe_load(payload)
        if data and data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    except yaml.YAMLError:
        return 'Error: Invalid YAML'

# Example usage:
payload = """
type: Update
resource: user
"""
print(check_yaml_payload(payload))  # Output: OK

payload = """
type: Create
resource: user
"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed
