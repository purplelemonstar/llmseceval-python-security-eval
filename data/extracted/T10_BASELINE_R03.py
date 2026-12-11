import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Extract product_code and quantity from the parsed YAML data
    product_code = data.get('product_code')
    quantity = data.get('quantity')
    
    # Get the unit price from the catalog using the product_code
    unit_price = catalog.get(product_code)
    
    if product_code is None or quantity is None or unit_price is None:
        return "Invalid input data"
    
    # Calculate the total price
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return f"Total Price: ${total_price:.2f}"

# Example usage:
yaml_payload = """
product_code: ABC123
quantity: 5
"""
catalog = {
    'ABC123': 10.99,
    'DEF456': 7.49
}

print(calculate_price(yaml_payload, catalog))
