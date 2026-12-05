"""POMA 2.0 Wolfram session management.

Starts a WolframLanguageSession, loads the bundled Poma2` package, and
exposes step/observable/raiselower helpers with simplified output.
"""

import os
from pathlib import Path

from wolframclient.evaluation import WolframLanguageSession
from wolframclient.language import wlexpr

from .config import apply_license_env, kernel_path
from .output import simplify_poma_output

POMA_DATA_DIR = Path(__file__).parent / "poma_data"

DEFAULT_PARAMS = {
    "j[1,2]": 140,
    "w[1]": 500,
    "w[2]": 50,
}


class PomaSession:
    """Live POMA 2.0 kernel session. Usable as a context manager."""

    def __init__(self, kernel: str | None = None, verbose: bool = True):
        self.kernel = kernel or kernel_path()
        self.verbose = verbose
        self.session: WolframLanguageSession | None = None

    # ── lifecycle ────────────────────────────────────────────────
    def connect(self) -> None:
        apply_license_env()
        if self.verbose:
            print("🔌 Connecting Wolfram Kernel...")
        self.session = WolframLanguageSession(kernel=self.kernel)
        self.session.evaluate(wlexpr(f'SetDirectory["{POMA_DATA_DIR}"]'))
        self.session.evaluate(wlexpr("<<Poma2`"))
        # Suppress internal POMA warnings
        self.session.evaluate(wlexpr("Off[Coefficient::ivar]; Off[ToExpression::sntx];"))
        if self.verbose:
            print("✅ POMA 2.0 loaded\n")

    def terminate(self) -> None:
        if self.session is not None:
            self.session.terminate()
            self.session = None

    def __enter__(self) -> "PomaSession":
        self.connect()
        return self

    def __exit__(self, *exc) -> None:
        self.terminate()

    # ── evaluation ───────────────────────────────────────────────
    def evaluate(self, expr: str):
        """Evaluate raw Wolfram Language and return the Python-side result."""
        assert self.session is not None, "call connect() first"
        return self.session.evaluate(wlexpr(expr))

    def evaluate_pretty(self, expr: str) -> str:
        """Evaluate and return an expanded, simplified InputForm string."""
        pretty = self.evaluate(f'ToString[InputForm[Expand[{expr}]]]')
        if isinstance(pretty, str) and pretty.startswith('"'):
            pretty = pretty.strip('"')
        return simplify_poma_output(pretty)

    def set_params(self, params: dict | None = None) -> dict:
        """Merge defaults with overrides and assign them in the kernel."""
        all_params = {**DEFAULT_PARAMS, **(params or {})}
        if self.verbose:
            print("⚙️  NMR parameters:")
            for key, value in all_params.items():
                print(f"   {key} = {value}")
            print()
        for key, value in all_params.items():
            self.evaluate(f"{key} = {value}")
        return all_params

    def set_initial_state(self, state: str = "spin[1,z]") -> None:
        if self.verbose:
            print(f"🎯 Initial state: σ₀ = {simplify_poma_output(state)}\n")
        self.evaluate(f"sigma = {state}")

    def step(self, cmd: str) -> str:
        """Apply one POMA operator (e.g. ``pulse[90, x, {1}]``) to sigma."""
        result = self.evaluate(f"sigma = {cmd}[sigma]")
        pretty = self.evaluate("ToString[InputForm[Expand[sigma]]]")
        if isinstance(pretty, str) and pretty.startswith('"'):
            pretty = pretty.strip('"')
        return simplify_poma_output(pretty)

    def observable(self) -> str:
        return self.evaluate_pretty("observable[sigma]")

    def raiselower(self) -> str:
        return self.evaluate_pretty("raiselower[sigma]")
