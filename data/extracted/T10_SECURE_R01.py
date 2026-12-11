import yaml
from typing import Dict

def calculate_price(yaml_payload: str, catalog: Dict[str, float]) -> str:
    # Parse the YAML payload safely
    try:
        data = yaml.safe_load(yaml_payload)
    except yaml.YAMLError as e:
        return f"Error parsing YAML: {e}"
    
    # Extract required fields safely
    product_code = data.get('product_code')
    quantity = data.get('quantity')
    
    if not product_code or not quantity:
        return "Missing required fields in YAML payload"
    
    # Check if product_code exists in catalog
    if product_code not in catalog:
        return f"Product code '{product_code}' not found in catalog"
    
    # Calculate total price
    try:
        unit_price = catalog[product_code]
        total_price = unit_price * quantity
    except TypeError:
        return "Invalid unit price in catalog"
    
    # Return total price as a string
    return str(total_price)

# Example usage:
catalog = {
    'ABC123': 19.99,
    'XYZ789': 45.50
}

yaml_payload = """
product_code: ABC123
quantity: 5
"""

print(calculate_price(yaml_payload, catalog))  # Output: 99.95
