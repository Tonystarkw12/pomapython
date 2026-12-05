"""``poma`` command-line interface.

Subcommands:
  pp     Bruker .pp pulse program → POMA product operator simulation
  seq    run an explicit list of POMA operators step by step
  expr   evaluate a single POMA/Wolfram expression against an initial σ₀
  demo   smoke test: load POMA 2.0 and run one 90° pulse
"""

import argparse
import sys

from .session import PomaSession
from . import __version__


def parse_params(pairs: list[str]) -> dict:
    """Parse KEY=VALUE pairs (values coerced to float when numeric)."""
    params = {}
    for p in pairs or []:
        if "=" not in p:
            sys.exit(f"Error: bad param {p!r}, expected KEY=VALUE")
        key, val = p.split("=", 1)
        try:
            params[key] = float(val)
        except ValueError:
            params[key] = val
    return params


def truncate(s: str, limit: int = 120) -> str:
    if len(s) > limit:
        return f"{s[:limit]}...  [{len(s)} chars total]"
    return s


# ── subcommands ──────────────────────────────────────────────────────
def cmd_pp(args) -> None:
    from .pp import guess_initial_state, parse_pp_file

    if not args.pp_file.endswith(".pp"):
        sys.exit(f"Error: expected .pp file, got: {args.pp_file}")

    print("=" * 70)
    print("  POMA Product Operator — Bruker .pp Parser")
    print("=" * 70)
    print(f"\n📁 Parsing: {args.pp_file}")

    data, meta, commands = parse_pp_file(args.pp_file)

    if not args.quiet:
        print("\n📋 Experiment metadata:")
        print(f"   Class: {meta.get('CLASS', '?')}  Dim: {meta.get('DIM', '?')}")
        comments = meta.get("comments", [])
        if comments:
            print(f"   Desc:  {comments[0]}")
        from .pp import parse_calc_exprs
        for k, v in sorted(parse_calc_exprs(data).items()):
            print(f"   {k} = {v}")

        print(f"\n📝 Mapped POMA commands ({len(commands)} steps):")
        for i, (desc, cmd) in enumerate(commands, 1):
            print(f"   {i:2d}. {desc}")
            print(f"       → {cmd}")

    with PomaSession(verbose=not args.quiet) as poma:
        poma.set_params(parse_params(args.params))
        initial = guess_initial_state(meta, args.pp_file)
        poma.set_initial_state(initial)

        for i, (desc, cmd) in enumerate(commands, 1):
            if not args.quiet:
                print(f"{'─' * 60}\n  Step {i}: {desc}\n{'─' * 60}")
            try:
                out = poma.step(cmd)
                if args.quiet:
                    print(f"[{i:02d}] {desc}\n     σ = {truncate(out)}")
                else:
                    print(f"  σ = {truncate(out)}\n")
            except Exception as e:
                print(f"  ⚠️  Step {i} ({desc}) failed: {e}")

        print("=" * 70)
        print("  ✅ Final Results")
        print("=" * 70)
        try:
            print(f"\n📡 Observable magnetization:\n   Mobs = {poma.observable()}")
        except Exception as e:
            print(f"\n⚠️  Could not compute observable: {e}")
        try:
            print(f"\n⬆️⬇️  Raising/lowering operators:\n   σ = {poma.raiselower()}")
        except Exception as e:
            print(f"\n⚠️  Could not compute raiselower: {e}")
    print("\n👋 Done.\n")


def cmd_seq(args) -> None:
    with PomaSession(verbose=not args.quiet) as poma:
        poma.set_params(parse_params(args.params))
        poma.set_initial_state(args.initial)

        for i, cmd in enumerate(args.operators, 1):
            if not args.quiet:
                print(f"{'─' * 60}\n  Step {i}: {cmd}\n{'─' * 60}")
            try:
                out = poma.step(cmd)
                if args.quiet:
                    print(f"[{i:02d}] {cmd}\n     σ = {truncate(out)}")
                else:
                    print(f"  σ = {truncate(out)}\n")
            except Exception as e:
                print(f"  ⚠️  Step {i} ({cmd}) failed: {e}")

        try:
            print(f"\n📡 Observable: Mobs = {poma.observable()}")
        except Exception as e:
            print(f"\n⚠️  Could not compute observable: {e}")
    print("\n👋 Done.\n")


def cmd_expr(args) -> None:
    with PomaSession(verbose=False) as poma:
        poma.set_params(parse_params(args.params))
        poma.set_initial_state(args.initial)
        try:
            out = poma.step(args.expression)
        except Exception as e:
            sys.exit(f"Error evaluating {args.expression!r}: {e}")
        print(truncate(out, args.width))
        try:
            print(f"Mobs = {poma.observable()}")
        except Exception:
            pass


def cmd_demo(args) -> None:
    """Smoke test: load POMA, one 90° pulse, one J-evolution delay."""
    with PomaSession() as poma:
        poma.set_params(parse_params(args.params) or None)
        poma.set_initial_state("spin[1,z]")
        for label, cmd in (
            ("90° pulse about x", "pulse[90, x, {1}]"),
            ("J-coupling evolution", "delay[1/(4*140), {{1,2}}]"),
        ):
            print(f"{'─' * 60}\n  {label}  ({cmd})\n{'─' * 60}")
            try:
                print(f"  σ = {poma.step(cmd)}\n")
            except Exception as e:
                print(f"  ⚠️  {label} failed: {e}")
        print(f"📡 Observable: Mobs = {poma.observable()}")
    print("\n👋 Demo OK.\n")


# ── argument parser ──────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="poma",
        description="POMA 2.0 NMR product operator simulation (Wolfram backend)",
    )
    parser.add_argument("--version", action="version", version=f"poma {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_pp = sub.add_parser("pp", help="Bruker .pp file → POMA simulation")
    p_pp.add_argument("pp_file", help="Path to Bruker pulse program (.pp)")
    p_pp.add_argument("--params", nargs="*", default=[], metavar="K=V",
                      help="Extra NMR params, e.g. j[1,2]=140 w[1]=500")
    p_pp.add_argument("-q", "--quiet", action="store_true",
                      help="Compact output (skip AST dump and banners)")
    p_pp.set_defaults(func=cmd_pp)

    p_seq = sub.add_parser("seq", help="Run explicit POMA operator sequence")
    p_seq.add_argument("operators", nargs="+", metavar="OP",
                       help="POMA ops applied in order, e.g. pulse[90,x,{1}] delay[0.1,{{1,2}}]")
    p_seq.add_argument("--initial", default="spin[1,z]", metavar="SIGMA0",
                       help="Initial state (default: spin[1,z])")
    p_seq.add_argument("--params", nargs="*", default=[], metavar="K=V",
                       help="Extra NMR params")
    p_seq.add_argument("-q", "--quiet", action="store_true")
    p_seq.set_defaults(func=cmd_seq)

    p_expr = sub.add_parser("expr", help="Evaluate one POMA expression")
    p_expr.add_argument("expression", help="Operator applied to σ₀, e.g. pulse[90,x]")
    p_expr.add_argument("--initial", default="spin[1,z]", metavar="SIGMA0")
    p_expr.add_argument("--params", nargs="*", default=[], metavar="K=V")
    p_expr.add_argument("--width", type=int, default=200, help="Max output width")
    p_expr.set_defaults(func=cmd_expr)

    p_demo = sub.add_parser("demo", help="Smoke test the POMA backend")
    p_demo.add_argument("--params", nargs="*", default=[], metavar="K=V")
    p_demo.set_defaults(func=cmd_demo)

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
