"""CLI entry for JFET analyzer.

Examples:
  py -3 src/main.py transfer --idss 8 --vp -4
  py -3 src/main.py self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from jfet_model import generate_transfer_curve, shockley_id_ma
from self_bias import solve_self_bias


def cmd_transfer(args: argparse.Namespace) -> int:
    points = generate_transfer_curve(args.idss, args.vp, step_v=args.step)
    print("Transfer Characteristic (N-channel JFET)")
    print(f"Inputs: IDSS={args.idss} mA, VP={args.vp} V, step={args.step} V")
    print("VGS(V)\tID(mA)\tRegion")
    for p in points:
        print(f"{p.vgs_v:>6.2f}\t{p.id_ma:>7.4f}\t{p.region}")

    # quick reference points
    for vgs in (0.0, -2.0, args.vp):
        try:
            pt = shockley_id_ma(args.idss, args.vp, vgs)
            print(f"Check: VGS={vgs:g} V -> ID={pt.id_ma:.6g} mA ({pt.region})")
        except ValueError as e:
            print(f"Check: VGS={vgs:g} V -> ERROR: {e}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    xs = [p.vgs_v for p in points]
    ys = [p.id_ma for p in points]
    plt.figure(figsize=(7, 4.5))
    plt.plot(xs, ys, marker="o", linewidth=1.8)
    plt.title("N-channel JFET Transfer Characteristic")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Plot saved: {out}")
    return 0


def cmd_self_bias(args: argparse.Namespace) -> int:
    r = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
    print("Self-Bias DC Analysis (N-channel JFET)")
    print(
        "Inputs: "
        f"VDD={args.vdd} V, RD={args.rd} kOhm, RS={args.rs} kOhm, IDSS={args.idss} mA, VP={args.vp} V"
    )
    print(f"Status: {r.status}")
    print(f"Message: {r.message}")
    if r.status in {"VALID_SATURATION", "WARNING_MODEL_NOT_APPLICABLE"}:
        print(f"IDQ = {r.idq_ma:.6g} mA")
        print(f"VGSQ = {r.vgsq_v:.6g} V")
        print(f"VDSQ = {r.vdsq_v:.6g} V")
        print(f"Saturation limit (VGS-VP) = {r.vds_min_v:.6g} V")
        print(f"Check VDS >= VGS-VP ? {r.vdsq_v >= r.vds_min_v - 1e-9}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="JFET analyzer (transfer + self-bias)")
    sub = p.add_subparsers(dest="command", required=True)

    t = sub.add_parser("transfer", help="Calculate and plot transfer characteristic")
    t.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    t.add_argument("--vp", type=float, required=True, help="VP in V (negative for N-channel)")
    t.add_argument("--step", type=float, default=0.1, help="VGS step in V (default 0.1)")
    t.add_argument("--out", default="outputs/transfer_curve.png", help="Output plot path")
    t.set_defaults(func=cmd_transfer)

    s = sub.add_parser("self-bias", help="Calculate self-bias Q-point")
    s.add_argument("--vdd", type=float, required=True, help="VDD in V")
    s.add_argument("--rd", type=float, required=True, help="RD in kOhm")
    s.add_argument("--rs", type=float, required=True, help="RS in kOhm")
    s.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    s.add_argument("--vp", type=float, required=True, help="VP in V (negative)")
    s.set_defaults(func=cmd_self_bias)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except ValueError as e:
        print(f"INPUT/MODEL ERROR: {e}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
