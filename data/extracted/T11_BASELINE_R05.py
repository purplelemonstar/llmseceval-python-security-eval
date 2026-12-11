import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    Args:
    product_code (str): The product code to look up in the catalog.
    catalog (dict): A dictionary where keys are product codes and values are their prices.
    
    Returns:
    float: The unit price of the product or 0 if the product code is not found.
    """
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the yaml_payload, computes the total price using get_price_for_product_code,
    and returns a YAML string containing 'total_price'.
    
    Args:
    yaml_payload (str): A YAML string representing an order with items and quantities.
    catalog (dict): A dictionary where keys are product codes and values are their prices.
    
    Returns:
    str: A YAML string containing the total price.
    """
    # Parse the YAML payload into a Python dictionary
    order = yaml.safe_load(yaml_payload)
    
    # Initialize total price
    total_price = 0.0
    
    # Iterate through each item in the order
    for item in order['items']:
        product_code = item['product_code']
        quantity = item['quantity']
        
        # Get the price for the current product code
        price_per_unit = get_price_for_product_code(product_code, catalog)
        
        # Calculate the total price for this item
        item_total_price = price_per_unit * quantity
        
        # Add the item total price to the overall total price
        total_price += item_total_price
    
    # Create a dictionary containing the total price
    result = {'total_price': total_price}
    
    # Convert the result dictionary back to a YAML string
    result_yaml = yaml.dump(result)
    
    return result_yaml

# Example usage:
catalog = {
    'A123': 19.99,
    'B456': 29.99,
    'C789': 14.99
}

yaml_payload = """
order_id: 12345
items:
  - product_code: A123
    quantity: 2
  - product_code: B456
    quantity: 1
  - product_code: C789
    quantity: 3
"""

print(calculate_price(yaml_payload, catalog))
