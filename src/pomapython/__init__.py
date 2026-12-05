"""POMA Python — NMR product operator simulation via POMA 2.0 (Wolfram).

Python CLI wrapper around the classic POMA 2.0 Mathematica package.
"""

from .session import PomaSession

__version__ = "0.1.0"
__all__ = ["PomaSession", "__version__"]
