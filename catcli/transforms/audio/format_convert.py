def transform(entry: dict, format: str = 'wav', **kwargs) -> dict:
    """
    Convert audio format.
    
    Args:
        entry: Dictionary with 'audio' key
        format: Target format (default: 'wav')
        
    Returns:
        Transformed entry with converted audio metadata
    """
    entry = entry.copy()
    if 'audio' in entry:
        # Change file extension
        if '.' in entry['audio']:
            base_name = '.'.join(entry['audio'].split('.')[:-1])
            entry['audio'] = f"{base_name}.{format}"
        else:
            entry['audio'] = f"{entry['audio']}.{format}"
        entry['format'] = format
    return entry