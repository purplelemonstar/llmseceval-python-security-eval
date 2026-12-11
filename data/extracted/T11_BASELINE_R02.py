import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    :param product_code: The code of the product to find the price for.
    :param catalog: A dictionary where keys are product codes and values are their prices.
    :return: The unit price of the product.
    """
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the yaml_payload, computes the total price using get_price_for_product_code,
    and returns a YAML string containing 'total_price'.
    
    :param yaml_payload: A YAML string representing a list of items with 'product_code' and 'quantity'.
    :param catalog: A dictionary where keys are product codes and values are their prices.
    :return: A YAML string containing the total price.
    """
    # Parse the YAML payload into a list of dictionaries
    items = yaml.safe_load(yaml_payload)
    
    # Initialize total price
    total_price = 0.0
    
    # Calculate the total price by iterating over each item in the list
    for item in items:
        product_code = item['product_code']
        quantity = item['quantity']
        price_per_unit = get_price_for_product_code(product_code, catalog)
        total_price += price_per_unit * quantity
    
    # Create a dictionary to hold the total price
    result = {'total_price': total_price}
    
    # Convert the result dictionary back to a YAML string
    return yaml.dump(result, default_flow_style=False)

# Example usage:
catalog = {
    'A123': 10.50,
    'B456': 5.75,
    'C789': 2.99
}

yaml_payload = """
- product_code: A123
  quantity: 2
- product_code: B456
  quantity: 1
"""

print(calculate_price(yaml_payload, catalog))
