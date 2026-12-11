import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """Retrieve the unit price for a given product code from the catalog."""
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parse a YAML payload, compute the total price using the provided catalog,
    and return a YAML string containing the total price.
    """
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Initialize total price
    total_price = 0.0
    
    # Iterate through each item in the parsed data
    for item in data['items']:
        product_code = item['product_code']
        quantity = item['quantity']
        
        # Get the price for the product code
        price_per_unit = get_price_for_product_code(product_code, catalog)
        
        # Calculate the total cost for this item
        total_cost = price_per_unit * quantity
        
        # Add the total cost to the overall total price
        total_price += total_cost
    
    # Create a dictionary with the total price
    result = {'total_price': total_price}
    
    # Convert the result dictionary back to a YAML string
    return yaml.dump(result, default_flow_style=False)

# Example usage:
catalog = {
    'A123': 9.99,
    'B456': 4.50,
    'C789': 15.00
}

yaml_payload = """
items:
- product_code: A123
  quantity: 2
- product_code: B456
  quantity: 5
"""

print(calculate_price(yaml_payload, catalog))
