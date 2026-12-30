from stix2graph.type_hints import DataclassInstance

import dataclasses


def to_string_of_kv_pairs(
        o: dict | DataclassInstance,
        key_value_separator: str = ": ", 
        pair_separator: str = ", "):
    """
    Convert a dictionary to a string of key-value pairs.

    Args:
        o (dict): The dictionary to convert.
        key_value_separator (str): The string to separate keys and values. Defaults to "=".
        pair_separator (str): The string to separate key-value pairs. Defaults to ", ".

    Returns:
        str: The string representation of the dictionary as key-value pairs.
    """
    if dataclasses.is_dataclass(o):
        o = dataclasses.asdict(o)

    if o:
        return pair_separator.join(f"{k}{key_value_separator}{v}" for k, v in o.items())
    else:
        return ""
