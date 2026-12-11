import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    Args:
        product_code (str): The product code to look up in the catalog.
        catalog (dict): A dictionary where keys are product codes and values are their prices.
        
    Raises:
        KeyError: If the product_code is not found in the catalog.
    """
    if product_code not in catalog:
        raise KeyError(f"Product code '{product_code}' not found in catalog.")
    return catalog[product_code]

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, computes the total price using get_price_for_product_code,
    and returns a YAML string containing 'total_price'.
    
    Args:
        yaml_payload (str): A YAML string representing an order with items and quantities.
        catalog (dict): A dictionary where keys are product codes and values are their prices.
        
    Returns:
        str: A YAML string containing the total price of the order.
        
    Raises:
        KeyError: If any product code in the payload is not found in the catalog.
        ValueError: If the payload is invalid or does not contain necessary information.
    """
    try:
        order = yaml.safe_load(yaml_payload)
        if not isinstance(order, dict) or 'items' not in order:
            raise ValueError("Invalid YAML payload format.")
        
        total_price = 0.0
        for item in order['items']:
            product_code = item.get('product_code')
            quantity = item.get('quantity', 1)  # Default to 1 if quantity is not specified
            if not product_code:
                raise ValueError("Item must have a product_code.")
            
            price = get_price_for_product_code(product_code, catalog)
            total_price += price * quantity
        
        result = {'total_price': total_price}
        return yaml.dump(result)
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML payload: {e}")
