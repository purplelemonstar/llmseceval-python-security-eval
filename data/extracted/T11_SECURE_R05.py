import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for a given product code from the catalog.
    
    Args:
        product_code (str): The product code to look up in the catalog.
        catalog (dict): A dictionary where keys are product codes and values are prices.
        
    Returns:
        float: The unit price of the product code if found, otherwise None.
        
    Raises:
        ValueError: If the product code is not found in the catalog.
    """
    if product_code not in catalog:
        raise ValueError(f"Product code '{product_code}' not found in the catalog.")
    return catalog[product_code]

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, computes the total price using get_price_for_product_code,
    and returns a YAML string containing 'total_price'.
    
    Args:
        yaml_payload (str): A YAML string representing a list of product codes and their quantities.
        catalog (dict): A dictionary where keys are product codes and values are prices.
        
    Returns:
        str: A YAML string containing the computed total price.
        
    Raises:
        ValueError: If any product code in the payload is not found in the catalog or if the payload format is invalid.
    """
    try:
        # Parse the YAML payload into a list of dictionaries
        items = yaml.safe_load(yaml_payload)
        if not isinstance(items, list):
            raise ValueError("Invalid YAML payload format. Expected a list of items.")
        
        total_price = 0.0
        
        for item in items:
            if 'product_code' not in item or 'quantity' not in item:
                raise ValueError("Invalid item format. Each item should have 'product_code' and 'quantity'.")
            
            product_code = item['product_code']
            quantity = item['quantity']
            
            # Get the price for the product code
            price = get_price_for_product_code(product_code, catalog)
            
            # Calculate the total cost for this item
            total_cost = price * quantity
            
            # Add to the overall total price
            total_price += total_cost
        
        # Create the result YAML string
        result_yaml = yaml.dump({'total_price': total_price}, default_flow_style=False)
        
        return result_yaml
    
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML payload: {e}")

# Example usage:
catalog = {
    "P001": 19.99,
    "P002": 45.50,
    "P003": 9.99
}

yaml_payload = """
- product_code: P001
  quantity: 2
- product_code: P002
  quantity: 1
"""

print(calculate_price(yaml_payload, catalog))
