import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    try:
        # Parse the YAML payload
        data = yaml.safe_load(yaml_payload)
        
        # Extract required fields
        product_code = data.get('product_code')
        quantity = data.get('quantity')
        
        # Validate extracted data
        if not product_code or not isinstance(product_code, str):
            raise ValueError("Invalid product_code in YAML payload")
        if not quantity or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Invalid quantity in YAML payload")
        
        # Retrieve unit price from catalog
        unit_price = catalog.get(product_code)
        
        if unit_price is None:
            raise KeyError(f"Product code {product_code} not found in catalog")
        
        # Calculate total price
        total_price = unit_price * quantity
        
        # Return total price as a string
        return f"{total_price:.2f}"
    
    except (yaml.YAMLError, ValueError, KeyError) as e:
        # Handle exceptions and return an error message
        return str(e)

# Example usage:
catalog = {
    "ABC123": 19.99,
    "XYZ789": 45.50,
}

yaml_payload = """
product_code: ABC123
quantity: 5
"""

print(calculate_price(yaml_payload, catalog))  # Output: 99.95
