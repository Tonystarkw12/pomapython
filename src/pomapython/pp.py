"""Bruker .pp pulse program → POMA command list.

Logic ported from the original repo-root ``pp_to_poma.py``. Parsing needs
the local ``bruker-lark`` package (install extra ``pp``); conversion of the
resulting AST is dependency-free.
"""

import re

PHASE_TO_AXIS = {0: "x", 1: "y", 2: "-x", 3: "-y"}


def _bruker_lark():
    try:
        from bruker_lark import ast_to_dict, parse_file  # noqa: F401
    except ImportError as e:
        raise ImportError(
            "bruker-lark is required for `poma pp` (extra: pip install "
            "pomapython[pp]); it is a local package, see the PomaCli skill"
        ) from e
    from bruker_lark import ast_to_dict, parse_file
    return parse_file, ast_to_dict


# ── delay / parameter resolution ─────────────────────────────────────
def parse_delay_unit(value_str: str) -> str:
    """Convert Bruker delay like '30m', '3u', '1s' to a seconds expression."""
    if not value_str:
        return value_str
    m = re.match(r"^([0-9.]+)\s*(u|m|s)?$", value_str.strip())
    if not m:
        return value_str
    num, unit = m.group(1), m.group(2)
    if unit == "u":
        return f"{num}/1000000"
    if unit == "m":
        return f"{num}/1000"
    return num  # already seconds


def parse_calc_exprs(data: dict) -> dict:
    """Extract all calc_expr variable definitions from the AST dict."""
    params = {}
    for line in data["lines"]:
        if line.get("type") != "calc_expr":
            continue
        expr = line["attributes"].get("expression", "")
        if "=" in expr:
            target, rhs = expr.split("=", 1)
            params[target.strip()] = rhs.strip()
    return params


def resolve_delay(name: str, params: dict) -> str:
    """Resolve a delay variable name to a Wolfram seconds expression."""
    raw = params.get(name, name)
    if re.match(r"^[0-9.]+\s*(u|m|s)?$", raw):
        return parse_delay_unit(raw)
    raw = raw.replace("1s", "1").replace("1m", "0.001").replace("1u", "0.000001")
    return raw


def resolve_pulse_angle(pulse_name: str, params: dict) -> str:
    """p1/p3 = 90°, p2/p4 = 180° (Bruker f1/f2 convention)."""
    if pulse_name in ("p2", "p4"):
        return "180"
    return "90"


def channel_to_spin(channel: str | None, pulse_name: str) -> int:
    """Map Bruker channel to spin number: f1→1, f2→2."""
    return 2 if channel == "f2" else 1


def extract_phase_axis(shadows: list) -> str:
    """Extract pulse axis info from phase reference shadows."""
    for s in shadows:
        if s.get("type") == "phase_ref":
            return f"phase:{s.get('name', '')}"
    return "x"


# ── sequence conversion ──────────────────────────────────────────────
def sequence_to_poma_commands(data: dict, params: dict) -> list[tuple[str, str]]:
    """Convert sequence lines to (description, POMA_wolfram_code) pairs."""
    commands = []

    def emit_rf_pulse(item):
        name = item.get("name", "p1")
        spin = channel_to_spin(item.get("channel"), name)
        angle = resolve_pulse_angle(name, params)
        phase_info = extract_phase_axis(item.get("shadows", []))
        desc = f"{angle}° pulse {name} on spin {spin}"
        if phase_info.startswith("phase:"):
            desc += f" ({phase_info})"
        commands.append((desc, f"pulse[{angle}, x, {{{spin}}}]"))

    for line in data["lines"]:
        if line.get("type") != "sequence_line":
            continue
        for item in line["attributes"].get("items", []):
            itype = item.get("type")
            if itype == "rf_pulse":
                emit_rf_pulse(item)
            elif itype == "delay":
                name = item.get("name", "")
                if name:
                    desc = f"delay({name})"
                    # Delays evolve under J-coupling on spin pair {1,2}
                    commands.append((desc, f"delay[{resolve_delay(name, params)}, {{{{1,2}}}}]"))
            elif itype == "pulse_group":
                for sub in item.get("items", []):
                    if sub.get("type") == "rf_pulse":
                        emit_rf_pulse(sub)

    return commands


def extract_metadata(data: dict) -> dict:
    """Extract metadata ($CLASS, $DIM), comments and phase definitions."""
    meta = {}
    for line in data["lines"]:
        ltype = line.get("type")
        attrs = line.get("attributes", {})
        if ltype == "metadata":
            key, val = attrs.get("key"), attrs.get("value")
            if key:
                meta[key] = val
        elif ltype == "comment":
            text = attrs.get("text", "")
            if text:
                meta.setdefault("comments", []).append(text)
        elif ltype == "phase_def":
            meta.setdefault("phases", {})[attrs.get("name", "")] = attrs.get("body", "")
    return meta


def guess_initial_state(meta: dict, pp_file: str) -> str:
    """Pick initial σ₀ from experiment type: two spins for HSQC/2D."""
    comments = " ".join(meta.get("comments", []))
    if "HSQC" in comments.upper() or "hsqc" in pp_file.lower() or meta.get("DIM") == "2D":
        return "spin[1,z] spin[2,z]"
    return "spin[1,z]"


# ── top-level pipeline ───────────────────────────────────────────────
def parse_pp_file(pp_file: str) -> tuple[dict, dict, list[tuple[str, str]]]:
    """Parse a .pp file → (ast_dict, metadata, poma_commands)."""
    parse_file, ast_to_dict = _bruker_lark()
    ast = parse_file(pp_file)
    data = ast_to_dict(ast)
    meta = extract_metadata(data)
    params = parse_calc_exprs(data)
    commands = sequence_to_poma_commands(data, params)
    return data, meta, commands
