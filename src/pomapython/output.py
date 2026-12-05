"""Output formatting helpers shared by the CLI and session."""

import re


def simplify_poma_output(result) -> str:
    """Render POMA kernel output compactly: I1x instead of Poma`spin[1,x]."""
    s = str(result)
    s = s.replace("Poma`", "")
    s = s.replace("spin[", "I")
    s = re.sub(r",\s*x\]", "x", s)
    s = re.sub(r",\s*y\]", "y", s)
    s = re.sub(r",\s*z\]", "z", s)
    s = re.sub(r",\s*plus\]", "+", s)
    s = re.sub(r",\s*minus\]", "-", s)
    return s


def clean_wolfram_result(result_str: str) -> str:
    """Clean Python-format artifacts from Wolfram results: tuples → lists,
    strip Global` prefixes, drop trailing commas in single-element lists."""
    s = result_str.replace("Global`", "")
    s = s.replace("(", "{").replace(")", "}")
    return re.sub(r"\{(\s*\w+)?\s*,\s*\}", r"{\1}", s)
