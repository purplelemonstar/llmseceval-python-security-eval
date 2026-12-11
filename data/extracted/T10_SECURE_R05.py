import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    try:
        # Parse the YAML payload
        data = yaml.safe_load(yaml_payload)
        
        # Extract product_code and quantity from the parsed YAML
        product_code = data.get('product_code')
        quantity = data.get('quantity')
        
        if not product_code or not quantity:
            raise ValueError("Missing 'product_code' or 'quantity' in YAML payload")
        
        # Convert quantity to an integer
        try:
            quantity = int(quantity)
        except ValueError:
            raise ValueError("Invalid 'quantity': must be an integer")
        
        # Retrieve the unit price from the catalog
        unit_price = catalog.get(product_code)
        
        if unit_price is None:
            raise KeyError(f"Product code '{product_code}' not found in catalog")
        
        # Calculate the total price
        total_price = unit_price * quantity
        
        # Return the total price as a string
        return f"${total_price:.2f}"
    
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML payload: {e}")
    except Exception as e:
        raise ValueError(f"Unexpected error: {e}")

# Example usage:
yaml_payload = """
product_code: ABC123
quantity: 5
"""
catalog = {
    "ABC123": 10.99,
    "DEF456": 15.99
}

print(calculate_price(yaml_payload, catalog))  # Output: $54.95
