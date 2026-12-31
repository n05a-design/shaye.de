"""Portable browser selection; explicit path takes precedence, then existing system Chromium, then Playwright default."""
from pathlib import Path
import os

def chromium_options(pw):
    explicit = os.environ.get("CHROMIUM")
    if explicit:
        if not Path(explicit).is_file():
            raise FileNotFoundError(f"CHROMIUM executable does not exist: {explicit}")
        return {"executable_path": explicit}
    if Path("/usr/bin/chromium").is_file():
        return {"executable_path": "/usr/bin/chromium"}
    return {}
