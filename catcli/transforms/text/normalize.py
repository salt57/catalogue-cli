import re
import string

def transform(entry: dict, **kwargs) -> dict:
    """
    Normalize text by removing punctuation and normalizing contractions.
    
    Args:
        entry: Dictionary with 'text' key
        
    Returns:
        Transformed entry with normalized text
    """
    entry = entry.copy()
    if 'text' in entry:
        text = entry['text']
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Convert to lowercase
        text = text.lower()
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        entry['text'] = text
    
    return entry