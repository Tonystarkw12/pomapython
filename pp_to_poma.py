#!/usr/bin/env python3
"""
Bruker .pp Pulse Program → POMA Product Operator Calculation

Parses a Bruker NMR pulse program (.pp) file using bruker-lark,
extracts pulse parameters and sequence, maps to POMA Wolfram Language
commands, and runs product operator simulation.

Usage:
    python pp_to_poma.py <path/to/file.pp> [--params KEY=VALUE ...]

Example:
    python pp_to_poma.py /home/tony/workshop/hsqcph.pp j[1,2]=140 w[1]=500 w[2]=50
"""

import sys
import os
import re
import argparse
import json

from bruker_lark import parse_file, ast_to_dict, print_ast_summary

# Wolfram kernel config
KERNEL_PATH = "/home/tony/wolfram/Executables/WolframKernel"
os.environ["WOLFRAM_LICENSE_SERVER"] = "mathematica.tsinghua.edu.cn"

from wolframclient.evaluation import WolframLanguageSession
from wolframclient.language import wlexpr


# ── Phase code → POMA axis mapping ──────────────────────────────────
# Bruker phase convention: 0=x, 1=y, 2=-x, 3=-y
# Default axis for pulses without explicit phase reference
PHASE_TO_AXIS = {0: "x", 1: "y", 2: "-x", 3: "-y"}

# ── Delay unit parsing ───────────────────────────────────────────────
def parse_delay_unit(value_str: str) -> str:
    """Convert Bruker delay like '30m', '3u', '1s' to seconds expression."""
    if not value_str:
        return value_str
    m = re.match(r"^([0-9.]+)\s*(u|m|s)?$", value_str.strip())
    if not m:
        return value_str
    num, unit = m.group(1), m.group(2)
    if unit == "u":
        return f"{num}/1000000"
    elif unit == "m":
        return f"{num}/1000"
    return num  # already seconds


def parse_calc_exprs(data: dict) -> dict:
    """Extract all calc_expr variable definitions from AST."""
    params = {}
    for line in data["lines"]:
        if line.get("type") != "calc_expr":
            continue
        expr = line["attributes"].get("expression", "")
        # Parse simple assignments like "p2=p1*2", "d4=1s/(cnst2*4)"
        if "=" in expr:
            target, rhs = expr.split("=", 1)
            target = target.strip()
            rhs = rhs.strip()
            params[target] = rhs
    return params


def resolve_delay(name: str, params: dict) -> str:
    """Resolve a delay variable name to a Wolfram expression."""
    raw = params.get(name, name)
    # If raw value is a Bruker delay like "30m", "3u", "1s", convert it
    if re.match(r"^[0-9.]+\s*(u|m|s)?$", raw):
        return parse_delay_unit(raw)
    # For expressions with variable references (like "1s/(cnst2*4)"),
    # convert Bruker units to Wolfram-compatible form
    raw = raw.replace("1s", "1").replace("1m", "0.001").replace("1u", "0.000001")
    return raw


def resolve_pulse_angle(pulse_name: str, params: dict) -> str:
    """Resolve pulse name (p1, p2, p3, p4) to flip angle in degrees."""
    # Convention: p1=90° (f1), p2=180° (f1), p3=90° (f2), p4=180° (f2)
    # But also resolve from calc_exprs
    raw = params.get(pulse_name, pulse_name)
    if pulse_name in ("p1", "p3"):
        return "90"
    elif pulse_name in ("p2", "p4"):
        return "180"
    return "90"  # default


def channel_to_spin(channel: str | None, pulse_name: str) -> int:
    """Map Bruker channel to spin number. f1→1, f2→2."""
    if channel == "f2":
        return 2
    return 1


def extract_phase_axis(shadows: list) -> str:
    """Extract pulse axis from phase reference shadows."""
    for s in shadows:
        if s.get("type") == "phase_ref":
            phase_name = s.get("name", "")
            return f"phase:{phase_name}"
    return "x"  # default


def sequence_to_poma_commands(data: dict, params: dict) -> list[tuple[str, str]]:
    """Convert sequence lines to (description, POMA_wolfram_code) pairs."""
    commands = []

    for line in data["lines"]:
        if line.get("type") != "sequence_line":
            continue
        items = line["attributes"].get("items", [])
        for item in items:
            itype = item.get("type")

            if itype == "rf_pulse":
                name = item.get("name", "p1")
                channel = item.get("channel")
                spin = channel_to_spin(channel, name)
                angle = resolve_pulse_angle(name, params)
                shadows = item.get("shadows", [])
                phase_info = extract_phase_axis(shadows)

                desc = f"{angle}° pulse {name} on spin {spin}"
                if phase_info.startswith("phase:"):
                    desc += f" ({phase_info})"

                cmd = f"pulse[{angle}, x, {{{spin}}}]"
                commands.append((desc, cmd))

            elif itype == "delay":
                name = item.get("name", "")
                if name:
                    wolfram_expr = resolve_delay(name, params)
                    desc = f"delay({name})"
                    # For delays, include J-coupling on spin pairs {1,2}
                    cmd = f"delay[{wolfram_expr}, {{{{1,2}}}}]"
                    commands.append((desc, cmd))

            elif itype == "pulse_group":
                # Recursively handle nested pulse groups
                for sub in item.get("items", []):
                    if sub.get("type") == "rf_pulse":
                        name = sub.get("name", "p1")
                        channel = sub.get("channel")
                        spin = channel_to_spin(channel, name)
                        angle = resolve_pulse_angle(name, params)
                        shadows = sub.get("shadows", [])
                        phase_info = extract_phase_axis(shadows)

                        desc = f"{angle}° pulse {name} on spin {spin}"
                        if phase_info.startswith("phase:"):
                            desc += f" ({phase_info})"

                        cmd = f"pulse[{angle}, x, {{{spin}}}]"
                        commands.append((desc, cmd))

    return commands


def extract_metadata(data: dict) -> dict:
    """Extract metadata ($CLASS, $DIM, etc.) from AST."""
    meta = {}
    for line in data["lines"]:
        if line.get("type") == "metadata":
            key = line["attributes"].get("key")
            val = line["attributes"].get("value")
            if key:
                meta[key] = val
        elif line.get("type") == "comment":
            text = line.get("attributes", {}).get("text", "")
            if text:
                meta.setdefault("comments", []).append(text)
        elif line.get("type") == "phase_def":
            name = line["attributes"].get("name", "")
            body = line["attributes"].get("body", "")
            meta.setdefault("phases", {})[name] = body
    return meta


def clean_wolfram_result(result_str: str) -> str:
    """Clean Python-format artifacts from Wolfram Language results.
    Wolfram returns Python tuples as (1, 2) but WL needs {1, 2}.
    Also strip Global` prefixes.
    """
    s = result_str
    # Strip Global` prefix
    s = s.replace("Global`", "")
    # Convert Python tuples to Wolfram lists
    s = s.replace("(", "{").replace(")", "}")
    # Remove trailing commas in single-element lists: {1,} → {1}
    import re
    s = re.sub(r"\{(\s*\w+)?\s*,\s*\}", r"{\1}", s)
    return s


def simplify_poma_output(result) -> str:
    """Simplify POMA output for display."""
    s = str(result)
    s = s.replace("Poma`", "")
    s = s.replace("spin[", "I")
    s = s.replace(", x]", "x")
    s = s.replace(", y]", "y")
    s = s.replace(", z]", "z")
    s = s.replace(", plus]", "+")
    s = s.replace(", minus]", "-")
    return s


def run_poma_simulation(pp_file: str, extra_params: dict | None = None):
    """Main simulation: parse .pp → extract params → run POMA."""
    # ── Step 1: Parse .pp file ──
    print("=" * 70)
    print("  POMA Product Operator — Bruker .pp Parser")
    print("=" * 70)
    print()

    print(f"📁 Parsing: {pp_file}")
    ast = parse_file(pp_file)
    data = ast_to_dict(ast)

    # Visual verify
    print("\n📋 AST Summary:")
    print_ast_summary(ast)

    # ── Step 2: Extract metadata and calc expressions ──
    meta = extract_metadata(data)
    params = parse_calc_exprs(data)

    print(f"\n📐 Experiment metadata:")
    print(f"   Class: {meta.get('CLASS', '?')}")
    print(f"   Dim:   {meta.get('DIM', '?')}")
    comments = meta.get("comments", [])
    if comments:
        print(f"   Desc:  {comments[0] if comments else '?'}")

    print(f"\n⚙️  Pulse parameters (from calc_expr):")
    for k, v in sorted(params.items()):
        print(f"   {k} = {v}")

    # ── Step 3: Convert sequence to POMA commands ──
    commands = sequence_to_poma_commands(data, params)

    print(f"\n📝 Mapped POMA commands ({len(commands)} steps):")
    for i, (desc, cmd) in enumerate(commands, 1):
        print(f"   {i:2d}. {desc}")
        print(f"       → {cmd}")

    # ── Step 4: Run POMA simulation ──
    print(f"\n🔌 Connecting Wolfram Kernel...")
    session = WolframLanguageSession(kernel=KERNEL_PATH)

    current_dir = os.path.realpath(os.path.dirname(__file__))
    poma_dir = os.path.join(current_dir, "poma-2.0")
    session.evaluate(wlexpr(f'SetDirectory["{poma_dir}"]'))
    session.evaluate(wlexpr("<<Poma2`"))
    # Suppress internal warnings
    session.evaluate(wlexpr("Off[Coefficient::ivar]; Off[ToExpression::sntx];"))
    print("✅ POMA 2.0 loaded\n")

    # Set parameters
    default_params = {
        "j[1,2]": 140,
        "w[1]": 500,
        "w[2]": 50,
    }
    all_params = {**default_params, **(extra_params or {})}

    print("⚙️  Setting NMR parameters:")
    for param, value in all_params.items():
        session.evaluate(wlexpr(f"{param} = {value}"))
        print(f"   {param} = {value}")
    print()

    # Determine initial state from experiment type
    dim = meta.get("DIM", "1D")
    if "HSQC" in " ".join(comments).upper() or "hsqc" in pp_file.lower():
        initial_state = "spin[1,z] spin[2,z]"
    elif dim == "2D":
        initial_state = "spin[1,z] spin[2,z]"
    else:
        initial_state = "spin[1,z]"

    print(f"🎯 Initial state: σ₀ = {simplify_poma_output(initial_state)}\n")

    # Initialize
    session.evaluate(wlexpr(f"sigma = {initial_state}"))

    # Execute sequence
    for i, (desc, cmd) in enumerate(commands, 1):
        print(f"{'─' * 60}")
        print(f"  Step {i}: {desc}")
        print(f"{'─' * 60}")

        try:
            result = session.evaluate(wlexpr(f"sigma = {cmd}[sigma]"))
            # Format in Wolfram using Expand + ToString to avoid Coefficient nesting
            pretty = session.evaluate(wlexpr(
                "ToString[InputForm[Expand[sigma]]]"
            ))
            # Remove surrounding quotes
            if isinstance(pretty, str) and pretty.startswith('"'):
                pretty = pretty.strip('"')
            output = simplify_poma_output(pretty)

            if len(output) > 120:
                print(f"  σ = {output[:120]}...")
                print(f"     [{len(output)} chars total]")
            else:
                print(f"  σ = {output}")
        except Exception as e:
            print(f"  ⚠️  Error: {e}")

        print()

    # ── Final results ──
    print("=" * 70)
    print("  ✅ Final Results")
    print("=" * 70)

    try:
        obs = session.evaluate(wlexpr("observable[sigma]"))
        pretty_obs = session.evaluate(wlexpr("ToString[InputForm[Expand[observable[sigma]]]]"))
        if isinstance(pretty_obs, str) and pretty_obs.startswith('"'):
            pretty_obs = pretty_obs.strip('"')
        print(f"\n📡 Observable magnetization:")
        print(f"   Mobs = {simplify_poma_output(pretty_obs)}")
    except Exception as e:
        print(f"\n⚠️  Could not compute observable: {e}")

    try:
        rl = session.evaluate(wlexpr("raiselower[sigma]"))
        pretty_rl = session.evaluate(wlexpr("ToString[InputForm[Expand[raiselower[sigma]]]]"))
        if isinstance(pretty_rl, str) and pretty_rl.startswith('"'):
            pretty_rl = pretty_rl.strip('"')
        print(f"\n⬆️⬇️  Raising/lowering operators:")
        print(f"   σ = {simplify_poma_output(pretty_rl)}")
    except Exception as e:
        print(f"\n⚠️  Could not compute raiselower: {e}")

    print()
    session.terminate()
    print("👋 Done.\n")


def main():
    parser = argparse.ArgumentParser(
        description="Bruker .pp → POMA Product Operator Simulation"
    )
    parser.add_argument("pp_file", help="Path to Bruker pulse program (.pp) file")
    parser.add_argument(
        "--params",
        nargs="*",
        default=[],
        help="Extra NMR params as KEY=VALUE (e.g. j[1,2]=140 w[1]=500 w[2]=50)",
    )
    args = parser.parse_args()

    # Parse extra params
    extra_params = {}
    for p in args.params:
        if "=" in p:
            key, val = p.split("=", 1)
            try:
                extra_params[key] = float(val)
            except ValueError:
                extra_params[key] = val

    if not args.pp_file.endswith(".pp"):
        print(f"Error: expected .pp file, got: {args.pp_file}")
        sys.exit(1)

    run_poma_simulation(args.pp_file, extra_params)


if __name__ == "__main__":
    main()
