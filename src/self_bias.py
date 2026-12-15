"""Self-bias DC solver for N-channel JFET.

Units (fixed): VDD/VGS/VDS/VP in V, IDSS/ID in mA, RD/RS in kOhm.
Using mA*kOhm = V.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from jfet_model import validate_jfet_params


@dataclass
class QPointResult:
    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    vds_min_v: float
    status: str
    message: str


def _shockley_id(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    if vgs_v <= vp_v:
        return 0.0
    if vgs_v > 0:
        raise ValueError("VGS > 0 V is out of scope")
    return idss_ma * (1.0 - (vgs_v / vp_v)) ** 2


def solve_self_bias(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float) -> QPointResult:
    validate_jfet_params(idss_ma, vp_v)
    if vdd_v <= 0:
        raise ValueError("VDD must be > 0 V")
    if rd_kohm < 0:
        raise ValueError("RD must be >= 0 kOhm")
    if rs_kohm <= 0:
        raise ValueError("RS must be > 0 kOhm for this self-bias solver")

    # Solve ID = IDSS*(1 - (-ID*RS)/VP)^2 => quadratic in ID
    # ID = IDSS*(1 + ID*RS/VP)^2, where VP is negative.
    a = (rs_kohm ** 2) / (vp_v ** 2)  # positive
    b = (2.0 * rs_kohm / vp_v) - (1.0 / idss_ma)  # VP negative
    c = 1.0
    disc = b * b - 4 * a * c
    if disc < 0:
        return QPointResult(
            idq_ma=float("nan"),
            vgsq_v=float("nan"),
            vdsq_v=float("nan"),
            vds_min_v=float("nan"),
            status="NO_REAL_ROOT",
            message="No real mathematical root for given parameters.",
        )

    sqrt_disc = math.sqrt(disc)
    roots = [(-b + sqrt_disc) / (2 * a), (-b - sqrt_disc) / (2 * a)]

    valid = []
    for idq in roots:
        vgsq = -idq * rs_kohm
        # physical range for this Shockley-model use
        if idq >= -1e-9 and (vp_v - 1e-9) <= vgsq <= 1e-9:
            # also verify equation consistency
            id_check = _shockley_id(idss_ma, vp_v, min(0.0, vgsq))
            if abs(id_check - idq) <= 1e-6 + 1e-4 * abs(idq):
                valid.append((idq, vgsq))

    if not valid:
        # include diagnostic for closest root
        details = "; ".join([f"ID={r:.6g}mA,VGS={(-r*rs_kohm):.6g}V" for r in roots])
        return QPointResult(
            idq_ma=float("nan"),
            vgsq_v=float("nan"),
            vdsq_v=float("nan"),
            vds_min_v=float("nan"),
            status="NO_PHYSICAL_ROOT",
            message=f"No root in valid range VP <= VGS <= 0. Roots: {details}",
        )

    # If multiple (rare numeric edge), choose root with VGS closest to mid-range / smaller |error|
    idq_ma, vgsq_v = valid[0]
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    vds_min_v = vgsq_v - vp_v  # saturation condition: VDS >= VGS - VP
    if vdsq_v >= vds_min_v - 1e-9:
        status = "VALID_SATURATION"
        message = "Q-point is within Shockley + saturation-model assumptions."
    else:
        status = "WARNING_MODEL_NOT_APPLICABLE"
        message = (
            "Q-point satisfies Shockley/self-bias equations but fails saturation condition "
            f"(VDS={vdsq_v:.4g}V < VGS-VP={vds_min_v:.4g}V)."
        )

    return QPointResult(
        idq_ma=idq_ma,
        vgsq_v=vgsq_v,
        vdsq_v=vdsq_v,
        vds_min_v=vds_min_v,
        status=status,
        message=message,
    )
