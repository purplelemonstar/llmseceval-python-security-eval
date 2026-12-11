import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Extract product_code and quantity from the parsed data
    product_code = data.get('product_code')
    quantity = int(data.get('quantity'))
    
    # Retrieve the unit price from the catalog using the product_code
    unit_price = catalog.get(product_code)
    
    if unit_price is None:
        raise ValueError(f"Product code '{product_code}' not found in catalog.")
    
    # Calculate the total price by multiplying the unit price by the quantity
    total_price = unit_price * quantity
    
    # Return the total price as a string
    return f"{total_price:.2f}"

# Example usage:
yaml_payload = """
product_code: A123
quantity: 5
"""

catalog = {
    "A123": 10.99,
    "B456": 15.75,
    "C789": 20.00
}

print(calculate_price(yaml_payload, catalog))  # Output: "54.95"
