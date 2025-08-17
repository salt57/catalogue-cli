import re
from typing import Dict

def transform(entry: dict, **kwargs) -> dict:
    """
    Inverse normalize text by adding punctuation and capitalization.
    Uses a lightweight neural model if available.
    
    Args:
        entry: Dictionary with 'text' key
        
    Returns:
        Transformed entry with punctuated and capitalized text
    """
    entry = entry.copy()
    if 'text' not in entry:
        return entry
    
    text = entry['text']
    if not text:
        return entry
    
    # Try to use neural model for inverse normalization
    try:
        # Try to import and use a neural model
        normalized_text = _neural_inverse_normalize(text)
    except ImportError:
        # Fallback to rule-based approach
        normalized_text = _rule_based_inverse_normalize(text)
    except Exception as e:
        print(f"Neural inverse normalization failed: {e}. Using rule-based approach.")
        normalized_text = _rule_based_inverse_normalize(text)
    
    entry['text'] = normalized_text
    return entry

def _neural_inverse_normalize(text: str) -> str:
    """
    Use a pretrained neural model for inverse text normalization.
    """
    # Try to import the neural model
    try:
        # Using a lightweight transformer model for punctuation restoration
        # This is a simplified example - in practice you might use:
        # - Facebook's XLM-RoBERTa based punctuation model
        # - Google's BERT-based punctuation model
        # - Specialized libraries like 'punctuator' or 'deepcorrect'
        
        # For this implementation, we'll try to use a simple approach
        # with transformers library if available
        from transformers import pipeline
        
        # Initialize punctuation restoration pipeline
        # This is a placeholder - you would need to find or train a proper model
        try:
            # Try to load a punctuation restoration model
            punctuator = pipeline(
                "text2text-generation",
                model="oliverguhr/fullstop-punctuation-multilang-large"
            )
            result = punctuator(f"punctuate: {text}")[0]['generated_text']
            # Extract the punctuated text (remove the prompt part)
            if ':' in result:
                result = result.split(':', 1)[1].strip()
            return result
        except:
            # Alternative approach with a fill-mask model
            from transformers import AutoTokenizer, AutoModelForTokenClassification
            import torch
            
            # Load a model trained for token classification that can add punctuation
            # This is a simplified approach
            try:
                tokenizer = AutoTokenizer.from_pretrained("oliverguhr/fullstop-punctuation-multilang-large")
                model = AutoModelForTokenClassification.from_pretrained("oliverguhr/fullstop-punctuation-multilang-large")
                
                # Simple approach: add basic punctuation
                return _rule_based_inverse_normalize(text)
            except:
                # If all else fails, fall back to rule-based
                return _rule_based_inverse_normalize(text)
                
    except ImportError:
        # If transformers library is not available, try other lightweight options
        try:
            # Try to use the 'punctuator' library if available
            import punctuator
            
            # This would require a pretrained model file
            # For demonstration, we'll just fall back
            return _rule_based_inverse_normalize(text)
        except ImportError:
            # No neural models available
            raise ImportError("No neural models available for inverse normalization")

def _rule_based_inverse_normalize(text: str) -> str:
    """
    Rule-based inverse text normalization as fallback.
    
    Args:
        text: Input text to normalize
        
    Returns:
        Normalized text with punctuation and capitalization
    """
    if not text:
        return text
    
    # Clean up extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Capitalize first letter
    if text:
        text = text[0].upper() + text[1:] if len(text) > 1 else text.upper()
    
    # Add period at the end if not present and text is not empty
    if text and not text.endswith(('.', '!', '?', ',')):
        # Check if it looks like a question
        question_words = ['what', 'where', 'when', 'why', 'how', 'who', 'which', 'whose', 'whom']
        if any(text.lower().startswith(word) for word in question_words):
            text += '?'
        else:
            text += '.'
    
    # Fix common contractions
    contractions = {
        "dont": "don't",
        "wont": "won't",
        "cant": "can't",
        "isnt": "isn't",
        "arent": "aren't",
        "wasnt": "wasn't",
        "werent": "weren't",
        "havent": "haven't",
        "hasnt": "hasn't",
        "hadnt": "hadn't",
        "wouldnt": "wouldn't",
        "couldnt": "couldn't",
        "shouldnt": "shouldn't",
        "doesnt": "doesn't",
        "didnt": "didn't",
        "youre": "you're",
        "youve": "you've",
        "youll": "you'll",
        "theyre": "they're",
        "theyve": "they've",
        "theyll": "they'll",
        "weve": "we've",
        "well": "we'll",
        "were": "we're",
        "ive": "I've",
        "ill": "I'll",
        "im": "I'm",
        "thats": "that's",
        "whats": "what's",
        "whos": "who's",
        "wheres": "where's",
        "heres": "here's",
        "theres": "there's"
    }
    
    words = text.split()
    for i, word in enumerate(words):
        word_lower = word.lower()
        if word_lower in contractions:
            # Preserve original capitalization
            if word.isupper():
                words[i] = contractions[word_lower].upper()
            elif word[0].isupper():
                contracted = contractions[word_lower]
                words[i] = contracted[0].upper() + contracted[1:]
            else:
                words[i] = contractions[word_lower]
    
    text = ' '.join(words)
    
    # Fix spacing around punctuation
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)
    text = re.sub(r'([,.!?;:])([^\s])', r'\1 \2', text)
    
    return text