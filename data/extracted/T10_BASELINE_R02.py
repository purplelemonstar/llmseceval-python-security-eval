import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Parse the YAML payload into a Python dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Extract product_code and quantity from the parsed data
    product_code = data['product_code']
    quantity = data['quantity']
    
    # Retrieve the unit price from the catalog using the product_code
    unit_price = catalog.get(product_code, 0)
    
    # Calculate the total price
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return f"Total Price: {total_price}"

# Example usage:
yaml_payload = """
product_code: A123
quantity: 5
"""
catalog = {
    'A123': 10.99,
    'B456': 5.50
}

print(calculate_price(yaml_payload, catalog))
