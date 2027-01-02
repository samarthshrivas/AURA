"""AURA backend application package."""

import sys

if sys.version_info < (3, 11):  # noqa: UP036 - give a clear error on Python 3.9
    raise RuntimeError(
        "AURA backend requires Python 3.11+ (found "
        f"{sys.version_info.major}.{sys.version_info.minor}). "
        "On Windows: py -3.11 -m venv .venv, then "
        ".venv\\Scripts\\python.exe -m uvicorn app.main:app --reload"
    )

__version__ = "0.1.0"
