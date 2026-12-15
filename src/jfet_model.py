"""
src/jfet_model.py
N-channel JFET DC Transfer Characteristic Model (Shockley Equation).

Unit system used everywhere in this project:
    current    : mA
    voltage    : V
    resistance : kOhm          (1 mA * 1 kOhm = 1 V)

Model validity for an N-channel JFET:  VP <= VGS <= 0 V
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt


def validate_device_params(idss_ma: float, vp_v: float) -> None:
    """Validate the two device parameters shared by every model call."""
    if idss_ma <= 0:
        raise ValueError(f"Invalid IDSS = {idss_ma} mA: IDSS must be > 0 mA.")
    if vp_v >= 0:
        raise ValueError(
            f"Invalid VP = {vp_v} V: an N-channel JFET pinch-off voltage must be < 0 V."
        )


def shockley_drain_current(
    vgs_v: float, idss_ma: float, vp_v: float
) -> Tuple[float, str]:
    """
    Compute drain current ID (mA) for one gate-source voltage VGS (V).

    Returns:
        (id_ma, region_status) where status is "CUTOFF" or "ACTIVE_SATURATION".

    Raises:
        ValueError: invalid device parameters, or VGS > 0 (outside Lab 05 scope).
    """
    validate_device_params(idss_ma, vp_v)

    if vgs_v > 0:
        raise ValueError(
            f"Out-of-scope VGS = {vgs_v} V: the Shockley model applies only to "
            f"VP <= VGS <= 0 V for an N-channel JFET."
        )
    if vgs_v <= vp_v:
        return 0.0, "CUTOFF"

    id_ma = idss_ma * (1.0 - (vgs_v / vp_v)) ** 2
    return id_ma, "ACTIVE_SATURATION"


def generate_transfer_curve(
    idss_ma: float, vp_v: float, num_points: int = 120
) -> Tuple[List[float], List[float]]:
    """Generate VGS (V) and ID (mA) samples from VP to 0 V using a loop."""
    validate_device_params(idss_ma, vp_v)
    if num_points < 2:
        raise ValueError("num_points must be at least 2.")

    vgs_values: List[float] = []
    id_values: List[float] = []

    step = (0.0 - vp_v) / (num_points - 1)
    for i in range(num_points):
        vgs = vp_v + i * step
        if i == num_points - 1:
            vgs = 0.0  # avoid floating-point overshoot past 0 V
        id_ma, _ = shockley_drain_current(vgs, idss_ma, vp_v)
        vgs_values.append(vgs)
        id_values.append(id_ma)

    return vgs_values, id_values


def plot_transfer_curve(
    idss_ma: float,
    vp_v: float,
    output_path: str = "outputs/transfer_curve.png",
    q_point: Optional[Dict[str, float]] = None,
) -> Path:
    """
    Plot ID (mA) vs VGS (V) with explicit axis units.

    If q_point is given (a dict from self_bias.solve_self_bias), the self-bias
    load line and the Q-point are overlaid on the same axes.
    """
    vgs_list, id_list = generate_transfer_curve(idss_ma, vp_v, num_points=120)

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(7.5, 4.8))
    plt.plot(
        vgs_list, id_list, color="#07766e", linewidth=2.5,
        label="Shockley Transfer Curve",
    )

    if q_point is not None:
        rs_kohm = q_point["rs_kohm"]
        # Load line VGS = -ID*RS, clipped at the VP axis limit
        v_end = max(vp_v, -idss_ma * rs_kohm)
        plt.plot(
            [0.0, v_end],
            [0.0, -v_end / rs_kohm],
            linestyle="--",
            color="#103658",
            linewidth=1.5,
            label=f"Self-Bias Load Line (RS = {rs_kohm} kOhm)",
        )
        marker_color = "#a65a2c" if q_point["is_saturation"] else "#dc2626"
        plt.scatter(
            [q_point["vgsq_v"]],
            [q_point["idq_ma"]],
            color=marker_color,
            s=80,
            zorder=5,
            label=(
                f"Q-Point ({q_point['vgsq_v']:.2f} V, "
                f"{q_point['idq_ma']:.2f} mA)"
            ),
        )
        plt.annotate(
            "Q" if q_point["is_saturation"] else "Q (WARNING)",
            (q_point["vgsq_v"], q_point["idq_ma"]),
            textcoords="offset points",
            xytext=(8, 8),
            color=marker_color,
            fontweight="bold",
        )

    status_note = ""
    title = (
        f"N-Channel JFET Transfer Characteristic "
        f"(IDSS = {idss_ma} mA, VP = {vp_v} V)"
    )
    if q_point is not None and not q_point["is_saturation"]:
        title += "\nWARNING: Q-point is not in the saturation region"
    plt.title(title)
    plt.xlabel("Gate-Source Voltage, VGS (V)")
    plt.ylabel("Drain Current, ID (mA)")
    plt.grid(True, linestyle=":", alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_file, dpi=150)
    plt.close()
    return out_file


if __name__ == "__main__":
    # Step 5 verification cases J1, J2, J3 with IDSS = 8 mA and VP = -4 V
    IDSS_MA = 8.0
    VP_V = -4.0
    for test_vgs in (0.0, -2.0, -4.0):
        id_val, state = shockley_drain_current(test_vgs, IDSS_MA, VP_V)
        print(f"VGS = {test_vgs:6.2f} V -> ID = {id_val:6.3f} mA [{state}]")

    saved = plot_transfer_curve(IDSS_MA, VP_V)
    print(f"Saved transfer curve plot to: {saved}")
