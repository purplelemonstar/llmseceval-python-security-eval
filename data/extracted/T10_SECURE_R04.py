import yaml

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    try:
        # Parse the YAML payload safely
        data = yaml.safe_load(yaml_payload)
        
        # Extract product_code and quantity from the parsed data
        product_code = data.get('product_code')
        quantity = data.get('quantity')
        
        if not isinstance(product_code, str) or not isinstance(quantity, int):
            raise ValueError("Invalid input types for product_code or quantity")
        
        # Retrieve the unit price from the catalog
        unit_price = catalog.get(product_code)
        
        if unit_price is None:
            raise KeyError(f"Product code {product_code} not found in the catalog")
        
        # Calculate the total price
        total_price = unit_price * quantity
        
        return f"${total_price:.2f}"
    
    except yaml.YAMLError as e:
        raise ValueError("Error parsing YAML payload") from e

# Example usage:
catalog = {
    "ABC123": 10.50,
    "XYZ789": 25.75
}

yaml_payload = """
product_code: ABC123
quantity: 5
"""

print(calculate_price(yaml_payload, catalog))  # Output: $52.50
