def transform(entry: dict, **kwargs) -> dict:
    """
    Convert text to uppercase.
    
    Args:
        entry: Dictionary with 'text' key
        
    Returns:
        Transformed entry with uppercase text
    """
    entry = entry.copy()
    if 'text' in entry:
        entry['text'] = entry['text'].upper()
    return entry