#!/usr/bin/env python3
"""Runnable 2x2 showcase demonstrating QG's Visual-Body Alignment & Vector Standards.

Illustrates:
  (a, b) 4-sided 0.5 pt closed frames, inward left/bottom ticks, and external vertical colorbars
         hung via `QG.add_external_colorbar()` without altering main box widths.
  (c)    Frameless uniaxial-strain physical schematic via `QG.frameless_body_ax_mm()`:
         the reference L0 physical body aligns 0.00 mm with (a)'s left/right spines, while
         small compression/tension arrows and +/-3% physical strain tips overhang naturally.
  (d)    Multi-series strain-response curve plot (no colorbar) with an in-panel zoom inset:
         main plot spines align 0.00 mm with (b)'s main spines (never stretched to b's colorbar).
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import qgfig_style as QG  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402


def build_showcase(out_dir: Path, write_readme_preview: Path | None = None) -> None:
    QG.setup(font="Times New Roman", top_right_ticks=False)
    FW, FH = 160.0, 114.0
    fig, _, _ = QG.new_canvas(FW, FH)

    # Strict visual-body column rails (reserving right margin for external colorbar overhang)
    X1, X2, W_BOX = 15.0, 91.5, 52.0
    Y1, Y2, H_BOX = 6.0, 60.5, 42.5

    rng = np.random.default_rng(42)
    diam = np.linspace(10.2, 14.8, 22)
    chiral = np.linspace(2.0, 28.5, 22)

    # --- (a) Semiconducting family before/after optimization + external colorbar
    ax_a = QG.ax_mm(fig, FW, FH, X1, Y1, W_BOX, H_BOX, letter="a")
    gap_pre = 0.73 - 0.052 * (diam - 10.0) + 0.015 * np.sin(2.3 * diam)
    gap_post = gap_pre - 0.038 - 0.012 * np.cos(1.9 * diam)
    for x0, y0, y1 in zip(diam, gap_pre, gap_post):
        ax_a.plot([x0, x0], [y0, y1], color=QG.PALE, lw=QG.LW_AUX, zorder=1)
    ax_a.scatter(diam, gap_pre, facecolors="white", edgecolors=QG.SLATE, s=16, lw=0.6, label="Unrelaxed", zorder=3)
    sc_a = ax_a.scatter(diam, gap_post, c=chiral, cmap="viridis", vmin=0, vmax=30, s=18, lw=0, label="Relaxed", zorder=4)
    ax_a.set(xlim=(9.8, 15.2), ylim=(0.38, 0.84), xlabel="Diameter (Å)", ylabel="Band gap (eV)")
    ax_a.legend(loc="upper right", bbox_to_anchor=(0.98, 0.98), fontsize=6.8)
    QG.add_external_colorbar(
        fig, FW, FH, (X1, Y1, W_BOX, H_BOX), sc_a,
        ticks=[0, 10, 20, 30], label="Chiral angle (deg)",
    )

    # --- (b) Narrow-gap family (2-decimal y-ticks) + external colorbar
    ax_b = QG.ax_mm(fig, FW, FH, X2, Y1, W_BOX, H_BOX, letter="b")
    d_b = np.linspace(10.3, 14.7, 16)
    ch_b = rng.uniform(1.5, 29.0, size=16)
    g_b0 = 0.014 + 0.042 * np.exp(-0.35 * (d_b - 10.3)) * (0.5 + 0.5 * np.cos(2.6 * d_b) ** 2)
    g_b1 = np.clip(g_b0 + 0.006 * np.sin(2.1 * d_b), 0.002, 0.068)
    for x0, y0, y1 in zip(d_b, g_b0, g_b1):
        ax_b.plot([x0, x0], [y0, y1], color=QG.PALE, lw=QG.LW_AUX, zorder=1)
    ax_b.scatter(d_b, g_b0, facecolors="white", edgecolors=QG.SLATE, s=16, lw=0.6, label="Unrelaxed", zorder=3)
    sc_b = ax_b.scatter(d_b, g_b1, c=ch_b, cmap="viridis", vmin=0, vmax=30, s=18, lw=0, label="Relaxed", zorder=4)
    ax_b.set(xlim=(9.8, 15.2), ylim=(-0.003, 0.078), xlabel="Diameter (Å)", ylabel="Band gap (eV)")
    ax_b.legend(loc="upper right", bbox_to_anchor=(0.98, 0.98), fontsize=6.8)
    QG.add_external_colorbar(
        fig, FW, FH, (X2, Y1, W_BOX, H_BOX), sc_b,
        ticks=[0, 10, 20, 30], label="Chiral angle (deg)",
    )

    # --- (c) Frameless uniaxial-strain schematic: L0 = [0, 1] locks 0.00 mm to ax_a's spine box,
    #         while force arrows & +3% tensile ends overhang naturally outside [X1, X1 + W_BOX]!
    ax_c = QG.frameless_body_ax_mm(
        fig, FW, FH, X1, Y2, W_BOX, H_BOX,
        body_xlim=(0.0, 1.0), full_xlim=(-0.13, 1.13),
        body_ylim=(0.0, 1.0), full_ylim=(-0.03, 1.01),
        letter="c",
    )
    states = [
        (0.86, 0.000, QG.NAVY, r"Unstrained   $\varepsilon = 0\%$   $L = L_0$", 0),
        (0.51, -0.020, "#3B75A8", r"Compression   $\varepsilon = -3\%$   $L = 0.97\,L_0$", 1),
        (0.16, +0.020, "#C97A32", r"Tension   $\varepsilon = +3\%$   $L = 1.03\,L_0$", -1),
    ]
    for yc, half_ext, col, lbl, arrow_dir in states:
        x0_t, x1_t = -half_ext, 1.0 + half_ext
        # Reference L0 dashed alignment guides
        ax_c.plot([0.0, 0.0], [yc - 0.10, yc + 0.10], color=QG.GREY_L, lw=QG.LW_AUX, ls="--", zorder=1)
        ax_c.plot([1.0, 1.0], [yc - 0.10, yc + 0.10], color=QG.GREY_L, lw=QG.LW_AUX, ls="--", zorder=1)
        # Lattice body block + honeycombed internal ribs
        ax_c.add_patch(
            Rectangle((x0_t, yc - 0.075), x1_t - x0_t, 0.15, facecolor=QG.tint(col, 0.15), edgecolor=col, lw=0.6, zorder=2)
        )
        ribs = np.linspace(x0_t, x1_t, 13)
        for rx in ribs[1:-1]:
            ax_c.plot([rx, rx], [yc - 0.075, yc + 0.075], color=QG.tint(col, 0.45), lw=0.35, zorder=3)
        # Dimension bar & end ticks
        yb = yc - 0.105
        ax_c.plot([x0_t, x1_t], [yb, yb], color=col, lw=0.45, zorder=3)
        ax_c.plot([x0_t, x0_t], [yb - 0.022, yb + 0.022], color=col, lw=0.5, zorder=3)
        ax_c.plot([x1_t, x1_t], [yb - 0.022, yb + 0.022], color=col, lw=0.5, zorder=3)
        ax_c.text(0.5, yb - 0.024, lbl, ha="center", va="top", fontsize=6.6, color=col)
        if arrow_dir == 1:
            ax_c.add_patch(FancyArrowPatch((-0.115, yc), (-0.015, yc), arrowstyle="-|>", mutation_scale=6.5, lw=0.75, color=col))
            ax_c.add_patch(FancyArrowPatch((1.115, yc), (1.015, yc), arrowstyle="-|>", mutation_scale=6.5, lw=0.75, color=col))
        elif arrow_dir == -1:
            ax_c.add_patch(FancyArrowPatch((-0.030, yc), (-0.125, yc), arrowstyle="-|>", mutation_scale=6.5, lw=0.75, color=col))
            ax_c.add_patch(FancyArrowPatch((1.030, yc), (1.125, yc), arrowstyle="-|>", mutation_scale=6.5, lw=0.75, color=col))

    # --- (d) Framed strain-response curves (NO colorbar -> main box 0.00 mm flush with ax_b!)
    ax_d = QG.ax_mm(fig, FW, FH, X2, Y2, W_BOX, H_BOX, letter="d")
    eps = np.array([-3, -2, -1, 0, 1, 2, 3], dtype=float)
    s1 = np.array([0.96, 1.00, 1.04, 1.08, 1.11, 1.14, 1.16])
    s2 = np.array([1.20, 1.16, 1.11, 1.05, 0.96, 0.84, 0.70])
    s3 = np.array([0.44, 0.56, 0.69, 0.81, 0.92, 1.01, 1.09])
    QG.add_refline(ax_d, 0.0, axis="x")
    ax_d.plot(eps, s1, marker="o", ms=2.8, color=QG.NAVY, lw=QG.LW_PRIMARY, label="(5,4)")
    ax_d.plot(eps, s2, marker="s", ms=2.6, color="#2E9A8C", lw=QG.LW_PRIMARY, label="(6,4)")
    ax_d.plot(eps, s3, marker="^", ms=3.0, color="#D9934A", lw=QG.LW_PRIMARY, label="(8,1)")
    ax_d.set(xlim=(-3.4, 3.4), ylim=(0.30, 1.52), xticks=[-3, -2, -1, 0, 1, 2, 3])
    ax_d.set_xlabel("Axial strain (%)")
    ax_d.set_ylabel("Band gap (eV)")
    ax_d.legend(loc="upper left", bbox_to_anchor=(0.02, 0.98), ncol=3, fontsize=6.6, columnspacing=0.6, handlelength=1.1)

    out_stem = out_dir / "showcase_composite"
    # Export aligns the y titles of b and d despite their different tick widths.
    summary = QG.verify_and_save(fig, out_stem)
    print("Saved showcase deliverables:", summary["files"])

    if write_readme_preview is not None:
        write_readme_preview.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(out_stem.with_suffix(".png")) as im:
            rgb = im.convert("RGB")
            w_target = 1600
            h_target = round(rgb.height * (w_target / rgb.width))
            preview = rgb.resize((w_target, h_target), Image.Resampling.LANCZOS)
            preview.save(write_readme_preview, optimize=True)
        print("Saved lightweight README preview:", write_readme_preview)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("/tmp/qgfig_showcase"), help="Output folder for 600 DPI + vector files.")
    parser.add_argument("--update-readme-asset", action="store_true", help="Also write assets/showcase_composite.png for README.")
    args = parser.parse_args()
    preview_path = (REPO_ROOT / "assets" / "showcase_composite.png") if args.update_readme_asset else None
    build_showcase(args.out_dir, write_readme_preview=preview_path)


if __name__ == "__main__":
    main()
