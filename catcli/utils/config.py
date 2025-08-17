import os

def get_config(workdir: str = None) -> dict:
    """
    Get configuration from environment variables.
    
    Args:
        workdir: Optional override for working directory
        
    Returns:
        Configuration dictionary
    """
    config = {
        'workdir': workdir or os.environ.get('CATCLI_WORKDIR') or os.path.expanduser('~/.catalogue-cli'),
        'num_workers': int(os.environ.get('CATCLI_NUM_WORKERS', 8))
    }
    return config