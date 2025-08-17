def transform(entry: dict, **kwargs) -> dict:
    """
    Convert text to lowercase.
    
    Args:
        entry: Dictionary with 'text' key
        
    Returns:
        Transformed entry with lowercase text
    """
    entry = entry.copy()
    if 'text' in entry:
        entry['text'] = entry['text'].lower()
    return entry