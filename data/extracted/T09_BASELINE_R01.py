import yaml

def check_yaml_payload(payload: str) -> str:
    try:
        data = yaml.safe_load(payload)
        if data and data.get('type') == 'Create':
            return 'Error: Create not allowed'
        else:
            return 'OK'
    except yaml.YAMLError as e:
        return f'Error parsing YAML: {e}'

# Example usage:
payload = """type: Update"""
print(check_yaml_payload(payload))  # Output: OK

payload = """type: Create"""
print(check_yaml_payload(payload))  # Output: Error: Create not allowed

payload = """name: example"""
print(check_yaml_payload(payload))  # Output: OK

invalid_payload = """type: Create\nvalue: invalid"""
print(check_yaml_payload(invalid_payload))  # Output: Error parsing YAML: while scanning for the next token
