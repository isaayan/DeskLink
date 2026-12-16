"""Make sure HTTPS works in the packaged app on every Mac and Linux.

The packaged Python looks for its certificate list where the build computer keeps it.
That folder is missing on many other computers, and then every HTTPS connection fails.
"""

import os
import ssl
import sys
from pathlib import Path


def ensure() -> None:
    """Point Python at the bundled certificate list when this system has none it can find."""
    if sys.platform == "win32" or os.environ.get("SSL_CERT_FILE"):
        return  # Windows has its own store, and an explicit choice always wins.
    paths = ssl.get_default_verify_paths()
    if paths.cafile or (paths.capath and any(Path(paths.capath).iterdir())):
        return
    try:
        import certifi
    except ImportError:
        return
    os.environ["SSL_CERT_FILE"] = certifi.where()
