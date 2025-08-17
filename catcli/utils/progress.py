from tqdm import tqdm
from contextlib import contextmanager

@contextmanager
def progress_bar(total: int, desc: str = "Processing"):
    """
    Create a progress bar context manager.
    
    Args:
        total: Total number of items
        desc: Description for the progress bar
    """
    pbar = tqdm(total=total, desc=desc, unit='items')
    try:
        yield pbar
    finally:
        pbar.close()