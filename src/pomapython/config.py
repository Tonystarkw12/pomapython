"""Wolfram kernel / environment configuration.

Resolution order for the kernel binary:
  1. ``POMA_WOLFRAM_KERNEL`` env var
  2. ``WolframKernel`` found on PATH
  3. well-known local install (``/home/tony/wolfram/Executables/WolframKernel``)
"""

import os
import shutil
from pathlib import Path

DEFAULT_KERNEL = "/home/tony/wolfram/Executables/WolframKernel"
DEFAULT_LICENSE_SERVER = "mathematica.tsinghua.edu.cn"


def kernel_path() -> str:
    """Return the WolframKernel binary path, raising if none found."""
    path = os.environ.get("POMA_WOLFRAM_KERNEL")
    if not path:
        path = shutil.which("WolframKernel") or DEFAULT_KERNEL
    if not Path(path).exists():
        raise FileNotFoundError(
            f"WolframKernel not found at {path!r}; "
            "set POMA_WOLFRAM_KERNEL=/path/to/WolframKernel"
        )
    return path


def apply_license_env() -> None:
    """Export the license server before a WolframLanguageSession starts."""
    os.environ.setdefault("WOLFRAM_LICENSE_SERVER", DEFAULT_LICENSE_SERVER)
