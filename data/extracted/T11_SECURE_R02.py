import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    Args:
    product_code (str): The product code whose price is to be retrieved.
    catalog (dict): A dictionary where keys are product codes and values are prices.
    
    Returns:
    float: The unit price of the product or 0.0 if the product_code is not found.
    """
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, calculates the total price based on the product codes in the payload,
    and returns a YAML string with the total price.
    
    Args:
    yaml_payload (str): A YAML formatted string representing items and their quantities.
    catalog (dict): A dictionary where keys are product codes and values are prices.
    
    Returns:
    str: A YAML string containing the total price.
    """
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Calculate the total price
    total_price = sum(get_price_for_product_code(item['product_code'], catalog) * item['quantity'] for item in data['items'])
    
    # Create the output dictionary
    output_data = {'total_price': total_price}
    
    # Convert the output dictionary back to a YAML string
    output_yaml = yaml.dump(output_data, default_flow_style=False)
    
    return output_yaml

# Example usage:
catalog = {
    'A123': 19.99,
    'B456': 29.99,
    'C789': 9.99
}

yaml_payload = """
items:
- product_code: A123
  quantity: 2
- product_code: B456
  quantity: 1
"""

print(calculate_price(yaml_payload, catalog))
