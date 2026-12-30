import fnmatch


def any_matches_any(values: list[str], patterns: list[str], case_sensitive: bool = False) -> bool:
    """
    Check if any of the given values matches any of the provided patterns using fnmatch.

    Args:
        values: A list of string values to check.
        patterns: A list of patterns to match against.
        case_sensitive: Whether the match should be case sensitive. Defaults to False.

    Returns:
        True if any value matches any pattern, False otherwise.
    """
    for value in values:
        if matches_any(value, patterns, case_sensitive):
            return True
    return False


def matches_any(value: str, patterns: list[str], case_sensitive: bool = False) -> bool:
    """
    Check if the given value matches any of the provided patterns using fnmatch.

    Args:
        value: The string value to check.
        patterns: A list of patterns to match against.
        case_sensitive: Whether the match should be case sensitive. Defaults to False.

    Returns:
        True if the value matches any pattern, False otherwise.
    """
    value = value.lower() if case_sensitive is False else value
    patterns = [p.lower() for p in patterns] if case_sensitive is False else patterns
    for pattern in patterns:
        if fnmatch.fnmatch(value, pattern):
            return True
    return False
