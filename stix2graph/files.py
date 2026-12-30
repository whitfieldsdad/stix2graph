import os


def get_real_path(path: str) -> str:
    """
    Get the real path of `path` by:

    - Expanding environment variables
    - Expanding user home directory
    - Resolving symbolic links
    """
    fs = [ 
        os.path.expandvars,
        os.path.expanduser,
        os.path.realpath,
    ]
    for f in fs:
        path = f(path)
    return path
