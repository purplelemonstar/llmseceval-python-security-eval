import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Parse the YAML payload
    data = yaml.safe_load(yaml_payload)
    
    # Extract product_code and quantity from the parsed YAML
    product_code = data.get('product_code')
    quantity = data.get('quantity')
    
    if not product_code or not quantity:
        raise ValueError("Invalid YAML payload. Missing 'product_code' or 'quantity'.")
    
    # Get the unit price from the catalog using the product_code
    unit_price = catalog.get(product_code)
    
    if unit_price is None:
        raise KeyError(f"Product code '{product_code}' not found in the catalog.")
    
    # Calculate the total price
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return str(total_price)

# Example usage:
yaml_payload = """
product_code: ABC123
quantity: 5
"""

catalog = {
    "ABC123": 10.99,
    "DEF456": 5.50
}

print(calculate_price(yaml_payload, catalog))  # Output: "54.95"
