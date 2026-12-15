"""
src/self_bias.py
DC Self-Bias Q-Point Solver for an N-channel JFET.

Unit system: ID in mA, resistors in kOhm, voltages in V (1 mA * 1 kOhm = 1 V).

Self-bias assumptions (Lab 05):
    Gate is grounded through RG and IG is approximately zero, so VG = 0 V and
        VGS = -ID * RS
    The operating point is the intersection of that load line with the
    Shockley transfer curve. Only the root inside VP <= VGS <= 0 is physical.
"""

from typing import Any, Dict

from jfet_model import (
    plot_transfer_curve,
    shockley_drain_current,
    validate_device_params,
)


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> Dict[str, Any]:
    """
    Solve the DC self-bias Q-point with bisection on [VP, 0].

    Returns a dict with IDQ (mA), VGSQ / VDSQ (V), the saturation boundary
    VGSQ - VP (V), and whether the model is applicable.
    """
    validate_device_params(idss_ma, vp_v)
    if vdd_v <= 0:
        raise ValueError(f"Invalid VDD = {vdd_v} V: VDD must be > 0 V.")
    if rd_kohm < 0:
        raise ValueError(f"Invalid RD = {rd_kohm} kOhm: RD must be >= 0 kOhm.")
    if rs_kohm <= 0:
        raise ValueError(
            f"Invalid RS = {rs_kohm} kOhm: RS must be > 0 kOhm for self-bias."
        )

    def residual(vgs: float) -> float:
        """f(VGS) = ID(shockley) - ID(load line); root where both agree."""
        id_shockley, _ = shockley_drain_current(vgs, idss_ma, vp_v)
        id_bias = -vgs / rs_kohm
        return id_shockley - id_bias

    # f(VP) = 0 - (-VP/RS) < 0 and f(0) = IDSS > 0, so a unique root exists.
    low = vp_v
    high = 0.0
    for _ in range(80):
        mid = 0.5 * (low + high)
        if residual(mid) <= 0.0:
            low = mid
        else:
            high = mid

    vgsq_v = 0.5 * (low + high)
    idq_ma = -vgsq_v / rs_kohm
    vd_v = vdd_v - idq_ma * rd_kohm
    vs_v = idq_ma * rs_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    vds_sat_v = vgsq_v - vp_v

    is_saturation = vdsq_v >= (vds_sat_v - 1e-9)
    status = "VALID_SATURATION" if is_saturation else "WARNING_NOT_IN_SATURATION"

    return {
        "idq_ma": idq_ma,
        "vgsq_v": vgsq_v,
        "vd_v": vd_v,
        "vs_v": vs_v,
        "vdsq_v": vdsq_v,
        "vds_sat_v": vds_sat_v,
        "rs_kohm": rs_kohm,
        "is_saturation": is_saturation,
        "status": status,
    }


def print_analysis_report(title: str, result: Dict[str, Any]) -> None:
    """Print the Q-point with explicit units and an explicit region verdict."""
    print(f"=== {title} ===")
    print(f"  IDQ       = {result['idq_ma']:.3f} mA")
    print(f"  VGSQ      = {result['vgsq_v']:.3f} V")
    print(f"  VDSQ      = {result['vdsq_v']:.3f} V")
    print(f"  VGSQ - VP = {result['vds_sat_v']:.3f} V (Saturation boundary)")
    if result["is_saturation"]:
        print(
            "  STATUS    = OK (Operating in Saturation Region: "
            "VDSQ >= VGSQ - VP)"
        )
    else:
        print(
            "  STATUS    = WARNING: Model not applicable! "
            "VDSQ < VGSQ - VP (Ohmic/Triode region)."
        )
    print()


if __name__ == "__main__":
    # Case J4: normal self-bias operation
    res_j4 = solve_self_bias(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
    print_analysis_report("Case J4 (VDD = 15 V)", res_j4)
    plot_transfer_curve(
        8.0, -4.0, output_path="outputs/transfer_curve.png", q_point=res_j4
    )
    print("Saved plot with J4 self-bias load line: outputs/transfer_curve.png")

    # Case J5: low VDD -> Q-point falls out of saturation, model warning required
    res_j5 = solve_self_bias(vdd_v=6.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
    print_analysis_report("Case J5 (VDD = 6 V)", res_j5)
    plot_transfer_curve(
        8.0, -4.0,
        output_path="outputs/transfer_curve_J5_warning.png",
        q_point=res_j5,
    )
    print("Saved warning plot: outputs/transfer_curve_J5_warning.png")
