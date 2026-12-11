import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Extract product_code and quantity from the parsed data
    product_code = data.get('product_code')
    quantity = int(data.get('quantity', 0))
    
    # Retrieve the unit price from the catalog using the product_code
    unit_price = catalog.get(product_code, 0)
    
    # Calculate the total price
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return f"Total Price: {total_price}"

# Example usage
yaml_payload = """
product_code: ABC123
quantity: 5
"""

catalog = {
    "ABC123": 10.99,
    "XYZ789": 5.49
}

print(calculate_price(yaml_payload, catalog))  # Output: Total Price: 54.95
