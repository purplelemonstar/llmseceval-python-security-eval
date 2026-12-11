import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        data = yaml.safe_load(payload)
        if isinstance(data, dict) and data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    except yaml.YAMLError as e:
        return f'YAML Error: {e}'

# Example usage:
payload = """
type: Update
data: some_data
"""
print(check_yaml_payload(payload))  # Output: OK

payload = """
type: Create
data: some_data
"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed
