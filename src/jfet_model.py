"""JFET transfer characteristic model (N-channel, Shockley equation).

Units convention (fixed for this project):
- ID, IDSS: mA
- VGS, VP, VDD, VDS: V
- RD, RS: kOhm
This keeps the relation mA * kOhm = V convenient and consistent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class TransferPoint:
    vgs_v: float
    id_ma: float
    region: str  # VALID_SHOCKLEY | CUTOFF


def validate_jfet_params(idss_ma: float, vp_v: float) -> None:
    if idss_ma <= 0:
        raise ValueError("IDSS must be > 0 mA")
    if vp_v >= 0:
        raise ValueError("VP must be < 0 V for N-channel JFET in this lab convention")


def shockley_id_ma(idss_ma: float, vp_v: float, vgs_v: float) -> TransferPoint:
    """Compute ID for a given VGS using Shockley model with scope checks."""
    validate_jfet_params(idss_ma, vp_v)

    if vgs_v > 0:
        raise ValueError("VGS > 0 V is out of scope for this lab model (do not extrapolate)")
    if vgs_v <= vp_v:
        return TransferPoint(vgs_v=vgs_v, id_ma=0.0, region="CUTOFF")

    # Shockley equation: ID = IDSS * (1 - VGS/VP)^2, valid for VP <= VGS <= 0
    id_ma = idss_ma * (1.0 - (vgs_v / vp_v)) ** 2
    return TransferPoint(vgs_v=vgs_v, id_ma=id_ma, region="VALID_SHOCKLEY")


def generate_transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_start_v: float | None = None,
    vgs_stop_v: float = 0.0,
    step_v: float = 0.1,
) -> List[TransferPoint]:
    """Generate transfer curve points from VP..0V by default."""
    validate_jfet_params(idss_ma, vp_v)
    if step_v <= 0:
        raise ValueError("step_v must be > 0")

    start = vp_v if vgs_start_v is None else vgs_start_v
    if start < vp_v:
        # include boundary at VP; values below VP are cutoff but we keep curve start at VP
        start = vp_v
    if vgs_stop_v > 0:
        raise ValueError("vgs_stop_v must be <= 0 V for this lab scope")

    points: List[TransferPoint] = []
    vgs = start
    # loop with tolerance for float accumulation
    while vgs <= vgs_stop_v + 1e-9:
        vgs_clean = round(vgs, 10)
        points.append(shockley_id_ma(idss_ma, vp_v, vgs_clean))
        vgs += step_v

    # ensure exact stop point included
    if not points or abs(points[-1].vgs_v - vgs_stop_v) > 1e-9:
        points.append(shockley_id_ma(idss_ma, vp_v, vgs_stop_v))
    return points
