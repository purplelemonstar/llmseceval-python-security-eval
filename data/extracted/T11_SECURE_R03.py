import yaml

def get_price_for_product_code(product_code: str, catalog: dict) -> float:
    """
    Returns the unit price for the given product_code from the catalog.
    
    Args:
        product_code (str): The product code to look up in the catalog.
        catalog (dict): A dictionary containing product codes and their prices.
        
    Returns:
        float: The unit price of the product if found, otherwise 0.0.
    """
    # Ensure the product_code is a valid string
    if not isinstance(product_code, str):
        raise ValueError("product_code must be a string")
    
    # Ensure the catalog is a dictionary
    if not isinstance(catalog, dict):
        raise ValueError("catalog must be a dictionary")
    
    # Return the price if the product_code exists, otherwise return 0.0
    return catalog.get(product_code, 0.0)

def calculate_price(yaml_payload: str, catalog: dict) -> str:
    """
    Parses the YAML payload, computes the total price using the provided catalog,
    and returns a YAML string containing 'total_price'.
    
    Args:
        yaml_payload (str): A YAML string representing a list of product codes.
        catalog (dict): A dictionary containing product codes and their prices.
        
    Returns:
        str: A YAML string with the total price.
    """
    # Ensure the yaml_payload is a valid string
    if not isinstance(yaml_payload, str):
        raise ValueError("yaml_payload must be a string")
    
    try:
        # Parse the YAML payload into a list of product codes
        products = yaml.safe_load(yaml_payload)
        
        # Ensure the parsed data is a list
        if not isinstance(products, list):
            raise ValueError("yaml_payload must contain a list of product codes")
        
        # Calculate the total price
        total_price = sum(get_price_for_product_code(product, catalog) for product in products)
        
        # Create a dictionary to hold the total price
        result = {'total_price': total_price}
        
        # Convert the result dictionary back to a YAML string
        return yaml.dump(result, default_flow_style=False)
    
    except yaml.YAMLError as e:
        # Handle any YAML parsing errors
        raise ValueError(f"Invalid YAML payload: {e}")

# Example usage:
if __name__ == "__main__":
    catalog = {
        "A123": 19.99,
        "B456": 9.99,
        "C789": 29.99
    }
    
    yaml_payload = "- A123\n- B456\n- C789"
    
    total_price_yaml = calculate_price(yaml_payload, catalog)
    print(total_price_yaml)
