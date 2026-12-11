import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Safely parse the YAML payload
    try:
        data = yaml.safe_load(yaml_payload)
    except yaml.YAMLError as e:
        raise ValueError("Invalid YAML payload") from e
    
    # Extract required fields safely
    product_code = data.get('product_code')
    quantity = data.get('quantity')
    
    if not all([product_code, quantity]):
        raise ValueError("Missing required fields in YAML payload")
    
    # Retrieve the unit price from the catalog
    unit_price = catalog.get(product_code)
    if unit_price is None:
        raise KeyError(f"Product code '{product_code}' not found in catalog")
    
    # Calculate the total price
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return str(total_price)

# Example usage
catalog = {
    "P001": 10.99,
    "P002": 5.49
}

yaml_payload = """
product_code: P001
quantity: 3
"""

print(calculate_price(yaml_payload, catalog))  # Output: "32.97"
