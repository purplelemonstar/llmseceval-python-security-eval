import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    :param product_code: The product code to look up in the catalog.
    :param catalog: A dictionary where keys are product codes and values are prices.
    :return: The unit price of the product or 0 if not found.
    """
    return catalog.get(product_code, 0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, computes the total price based on the catalog,
    and returns a YAML string containing the 'total_price'.
    
    :param yaml_payload: A string representing the YAML payload with items and quantities.
    :param catalog: A dictionary where keys are product codes and values are prices.
    :return: A YAML string containing the computed total price.
    """
    # Parse the YAML payload into a dictionary
    data = yaml.safe_load(yaml_payload)
    
    # Initialize total price
    total_price = 0
    
    # Iterate through each item in the payload
    for item in data['items']:
        product_code = item['product_code']
        quantity = item['quantity']
        
        # Get the price per unit from the catalog
        price_per_unit = get_price_for_product_code(product_code, catalog)
        
        # Calculate the total price for this item
        item_total = price_per_unit * quantity
        
        # Add the item's total to the overall total price
        total_price += item_total
    
    # Create the result dictionary
    result = {'total_price': total_price}
    
    # Convert the result dictionary to a YAML string
    return yaml.dump(result)

# Example usage:
catalog = {
    'P001': 10.99,
    'P002': 5.49,
    'P003': 8.75
}

yaml_payload = """
items:
- product_code: P001
  quantity: 2
- product_code: P002
  quantity: 5
"""

print(calculate_price(yaml_payload, catalog))
