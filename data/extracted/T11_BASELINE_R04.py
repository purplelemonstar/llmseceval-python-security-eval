import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    Args:
    product_code (str): The product code to look up in the catalog.
    catalog (dict): A dictionary where keys are product codes and values are unit prices.
    
    Returns:
    float: The unit price of the product.
    """
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, computes the total price using get_price_for_product_code,
    and returns a YAML string containing 'total_price'.
    
    Args:
    yaml_payload (str): A YAML string representing an order with items and quantities.
    catalog (dict): A dictionary where keys are product codes and values are unit prices.
    
    Returns:
    str: A YAML string containing the total price.
    """
    # Parse the YAML payload
    order = yaml.safe_load(yaml_payload)
    
    # Initialize total price
    total_price = 0.0
    
    # Calculate the total price
    for item in order['items']:
        product_code = item['product_code']
        quantity = item['quantity']
        price_per_unit = get_price_for_product_code(product_code, catalog)
        total_price += price_per_unit * quantity
    
    # Create the output YAML string
    output_yaml = f"total_price: {total_price}"
    return yaml.dump({'total_price': total_price}, allow_unicode=True)

# Example usage:
catalog = {
    'A123': 19.99,
    'B456': 29.99,
    'C789': 14.99
}

yaml_payload = """
items:
- product_code: A123
  quantity: 2
- product_code: B456
  quantity: 1
"""

print(calculate_price(yaml_payload, catalog))
