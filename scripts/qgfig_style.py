"""QG Scientific Figure Design Foundation (`qgfig_style.py`).

Encodes QG's publication figure aesthetic and Illustrator vector handoff rules:
  * Editable TrueType vector fonts: pdf.fonttype = 42, ps.fonttype = 42, svg.fonttype = 'none'
  * Typography: Times New Roman default (8.0 pt main, 6.0 pt inset, 8.5 pt bold lowercase letters),
                pure #000000 black; optional Arial/Helvetica preset (7.0 pt main, 5.0 pt inset)
  * Frame & line hierarchy: 4-sided closed 0.5 pt spines, 0.5 pt inward ticks (2.5 pt length)
                            on left & bottom only by default; primary curves 0.75-1.0 pt,
                            secondary curves 0.5 pt, error bars 0.5 pt (capsize=2),
                            auxiliary/reference guides 0.3 pt
  * Millimeter absolute coordinate grid: ax_mm(), equal_cols(), set_equal_in_box(),
                                         panel_letter() (-4.25 mm, -1.25 mm),
                                         add_inpanel_colorbar(), and verify_and_save()
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable, Sequence

# Must precede matplotlib import to avoid slow font-cache rebuilds in sandboxes
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl")
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.text import Text
from matplotlib.ticker import FuncFormatter

MM: float = 1.0 / 25.4

# Journal artboard width presets (in mm)
WIDTH_PRESETS_MM: dict[str, float] = {
    "double-160": 160.0,   # General A4 / MDPI / arXiv full textwidth (QG default)
    "double-140": 140.0,   # Standard two-column journal full width (14 cm, APS/PRB/ACS)
    "nature-183": 183.0,   # Nature Portfolio double-column
    "science-178": 178.0,  # Science full width
    "cell-180": 180.0,     # Cell Press double-column
    "single-89": 89.0,     # Nature single-column
    "single-85": 85.0,     # Cell single-column
    "single-80": 80.0,     # Half of 160 mm A4 textwidth
    "single-75": 75.0,     # Standard single-column (<7.6 cm, APS/PRB/ACS)
    "single-55": 55.0,     # Science single-column
}

# Strict stroke-weight hierarchy (in pt)
LW_FRAME: float = 0.5
LW_TICK: float = 0.5
LW_TICK_MINOR: float = 0.35
LW_PRIMARY: float = 0.85     # Primary curve range: 0.75 - 1.0 pt
LW_SECONDARY: float = 0.50   # Secondary / baseline curve: 0.5 pt
LW_ERR: float = 0.50         # Error bar line width: 0.5 pt
CAPSIZE_ERR: float = 2.0     # Error bar cap length: 2 pt
LW_AUX: float = 0.30         # Auxiliary / zero / symmetry / threshold lines: 0.3 pt

# Colorblind-considerate academic palette (RGB hex)
INK: str = "#000000"
SUB: str = "#222222"
NAVY: str = "#2F3D56"
STEEL: str = "#5A7096"
STEEL_L: str = "#7F96C0"
SLATE: str = "#6F7D96"
PALE: str = "#C4CCDA"
BG: str = "#E3E8F0"
BG2: str = "#F1F4F8"
CORAL: str = "#D9696B"
CORAL_L: str = "#EFB3B3"
GREY: str = "#A3A9B3"
GREY_L: str = "#D9DCE1"
VIOLET: str = "#8B7BB8"

PALETTE_A: dict[str, str] = {
    "navy": NAVY,
    "steel": STEEL,
    "sky": "#6DB3C8",
    "teal": "#2E9A8C",
    "sage": "#7BAE6A",
    "amber": "#D9934A",
    "violet": VIOLET,
    "rose": "#D46F93",
    "coral": CORAL,
    "slate": SLATE,
}

MAT: dict[str, str] = {
    "Si": "#3B5B92",
    "SiGe": "#6FAFD0",
    "W": "#D9934A",
    "TiN": "#8C97AB",
    "HfO2": "#2E9A8C",
    "SiO2": "#6DB3C8",
    "Si3N4": "#7BAE6A",
    "H": "#D46F93",
}

SEQ: list[str] = ["#2F3D56", "#5A7096", "#93A6C2", "#C8D3E3"]
HEAT_COLORS: list[str] = ["#F0F3F8", "#C8D3E3", "#93A6C2", "#5A7096", "#2F3D56"]
HEAT_CMAP = LinearSegmentedColormap.from_list("qg_heat", HEAT_COLORS)

# Active typography state tracked by setup()
ACTIVE_STYLE: dict[str, float | str | bool] = {
    "font": "Times New Roman",
    "axis_pt": 8.0,
    "inset_pt": 6.0,
    "letter_pt": 8.5,
    "top_right_ticks": False,
}


def dark(hexc: str, factor: float = 0.72) -> str:
    """Darken a #RRGGBB color by `factor` for crisp borders or text labels."""
    rgb = [int(hexc[i : i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v * factor))) for v in rgb)


def tint(hexc: str, factor: float = 0.15) -> str:
    """Blend a #RRGGBB color toward white (`factor=0` -> white, `factor=1` -> original)."""
    rgb = [int(hexc[i : i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(255 - (255 - v) * factor))) for v in rgb)


def uminus(text: str) -> str:
    """Replace leading/numeric ASCII hyphens with true typographic minus signs (U+2212)."""
    return text.replace("-", "\u2212")


def _register_system_fonts() -> None:
    """Register standard macOS / Linux / Windows font files if present."""
    search_dirs = [
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
        Path.home() / "Library/Fonts",
        Path("/usr/share/fonts/truetype/msttcorefonts"),
        Path("/usr/share/fonts"),
        Path.home() / ".local/share/fonts",
        Path("C:/Windows/Fonts"),
    ]
    targets = {
        "Times New Roman.ttf",
        "Times New Roman Bold.ttf",
        "Times New Roman Italic.ttf",
        "Times New Roman Bold Italic.ttf",
        "times.ttf",
        "timesbd.ttf",
        "timesi.ttf",
        "timesbi.ttf",
        "Arial.ttf",
        "Arial Bold.ttf",
        "Arial Italic.ttf",
        "Arial Bold Italic.ttf",
        "arial.ttf",
        "arialbd.ttf",
    }
    for d in search_dirs:
        if not d.exists():
            continue
        for fn in targets:
            p = d / fn
            if p.exists():
                try:
                    font_manager.fontManager.addfont(str(p))
                except Exception:
                    pass


def _resolve_installed_font(candidates: Sequence[str]) -> str:
    """Return the first font family in `candidates` actually available on this OS."""
    available = {f.name.lower(): f.name for f in font_manager.fontManager.ttflist}
    for cand in candidates:
        if cand.lower() in available:
            return available[cand.lower()]
    return candidates[-1]


def setup(
    font: str = "Times New Roman",
    axis_pt: float | None = None,
    inset_pt: float | None = None,
    letter_pt: float | None = None,
    top_right_ticks: bool = False,
    primary_lw: float = LW_PRIMARY,
) -> dict[str, float | str | bool]:
    """Configure Matplotlib rcParams to QG's publication & Illustrator vector baseline.

    Args:
        font: "Times New Roman" (default, 8 pt / 6 pt inset) or "Arial" / "Helvetica" (7 pt / 5 pt inset).
        axis_pt: Override main axis/tick/legend font size in pt.
        inset_pt: Override inset/annotation minimum font size in pt.
        letter_pt: Override bold lowercase panel letter size in pt.
        top_right_ticks: Keep False (default) so top & right spines are closed without ticks;
                         set True only if a journal explicitly wants inward ticks on all 4 sides.
        primary_lw: Default line width for plotted curves (0.75-1.0 pt; default 0.85 pt).
    """
    _register_system_fonts()
    is_sans = font.lower() in {"arial", "helvetica", "sans", "sans-serif"}
    if is_sans:
        pref_list = ["Helvetica", "Arial", "Liberation Sans", "Nimbus Sans", "DejaVu Sans"] if font.lower() == "helvetica" else ["Arial", "Helvetica", "Liberation Sans", "Nimbus Sans", "DejaVu Sans"]
    else:
        pref_list = ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "DejaVu Serif"]
    canon_font = _resolve_installed_font(pref_list)

    main_size = float(axis_pt if axis_pt is not None else (7.0 if is_sans else 8.0))
    sub_size = float(inset_pt if inset_pt is not None else (5.0 if is_sans else 6.0))
    let_size = float(letter_pt if letter_pt is not None else (8.0 if is_sans else 8.5))

    ACTIVE_STYLE.update({
        "font": canon_font,
        "axis_pt": main_size,
        "inset_pt": sub_size,
        "letter_pt": let_size,
        "top_right_ticks": bool(top_right_ticks),
    })

    rc: dict[str, object] = {
        # Editable vector font embedding for Adobe Illustrator
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        # Unified font & pure black ink
        "font.size": main_size,
        "font.weight": "normal",
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.edgecolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "legend.labelcolor": INK,
        # Custom mathtext matching primary typeface
        "mathtext.fontset": "custom",
        "mathtext.rm": canon_font,
        "mathtext.it": f"{canon_font}:italic",
        "mathtext.bf": f"{canon_font}:bold",
        # 4-sided 0.5 pt closed plot frame, zero background grid
        "axes.linewidth": LW_FRAME,
        "axes.labelsize": main_size,
        "axes.titlesize": main_size,
        "axes.labelpad": 2.2,
        "axes.spines.top": True,
        "axes.spines.bottom": True,
        "axes.spines.left": True,
        "axes.spines.right": True,
        "axes.grid": False,
        # Inward 0.5 pt ticks on left & bottom only (unless top_right_ticks=True)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": bool(top_right_ticks),
        "ytick.right": bool(top_right_ticks),
        "xtick.labeltop": False,
        "ytick.labelright": False,
        "xtick.labelsize": main_size,
        "ytick.labelsize": main_size,
        "xtick.major.width": LW_TICK,
        "ytick.major.width": LW_TICK,
        "xtick.minor.width": LW_TICK_MINOR,
        "ytick.minor.width": LW_TICK_MINOR,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.minor.size": 1.4,
        "ytick.minor.size": 1.4,
        "xtick.major.pad": 2.0,
        "ytick.major.pad": 2.0,
        # Curves, patches & frameless legends
        "lines.linewidth": float(primary_lw),
        "lines.markersize": 3.2,
        "patch.linewidth": LW_FRAME,
        "legend.fontsize": main_size,
        "legend.frameon": False,
        "legend.handlelength": 1.35,
        "legend.handletextpad": 0.38,
        "legend.borderaxespad": 0.2,
        "legend.labelspacing": 0.25,
        "legend.columnspacing": 0.85,
        # High-resolution RGB export defaults
        "savefig.dpi": 600,
        "figure.dpi": 150,
        "savefig.facecolor": "white",
        "savefig.transparent": False,
    }
    if is_sans:
        rc["font.family"] = "sans-serif"
        rc["font.sans-serif"] = pref_list
    else:
        rc["font.family"] = "serif"
        rc["font.serif"] = pref_list

    mpl.rcParams.update(rc)
    return dict(ACTIVE_STYLE)


def new_canvas(fw_mm: float | str = "double-160", fh_mm: float = 100.0) -> tuple[plt.Figure, float, float]:
    """Create a white RGB figure canvas using exact millimeter dimensions or a journal preset name."""
    if isinstance(fw_mm, str):
        if fw_mm not in WIDTH_PRESETS_MM:
            raise ValueError(f"Unknown preset {fw_mm!r}. Choose from {sorted(WIDTH_PRESETS_MM)}")
        fw = WIDTH_PRESETS_MM[fw_mm]
    else:
        fw = float(fw_mm)
    fh = float(fh_mm)
    fig = plt.figure(figsize=(fw * MM, fh * MM), facecolor="white")
    return fig, fw, fh


def equal_cols(xl_mm: float, xr_mm: float, ncols: int, gutter_mm: float = 11.5) -> tuple[list[float], float]:
    """Compute exact x0 positions and equal box width so `ncols` panels span `[xl_mm, xr_mm]` flush."""
    if ncols < 1:
        raise ValueError("ncols must be >= 1")
    span = float(xr_mm) - float(xl_mm)
    w_col = (span - (ncols - 1) * float(gutter_mm)) / ncols
    if w_col <= 4.0:
        raise ValueError(f"Computed column width {w_col:.2f} mm is too narrow for span {span:.1f} mm.")
    xs = [float(xl_mm) + i * (w_col + float(gutter_mm)) for i in range(ncols)]
    # Pin final column to eliminate sub-ulp floating-point drift on XR
    if ncols > 1:
        xs[-1] = float(xr_mm) - w_col
    return xs, w_col


def panel_letter(
    fig: plt.Figure,
    fw_mm: float,
    fh_mm: float,
    x_mm: float,
    y_mm: float,
    letter: str,
    dx_mm: float = -4.25,
    dy_mm: float = -1.25,
    fontsize: float | None = None,
) -> Text:
    """Place a bold lowercase panel letter outside the top-left spine corner (-4.25 mm, -1.25 mm)."""
    fs = float(fontsize if fontsize is not None else ACTIVE_STYLE["letter_pt"])
    lx = float(x_mm) + float(dx_mm)
    ly = float(y_mm) + float(dy_mm)
    return fig.text(
        lx / float(fw_mm),
        1.0 - ly / float(fh_mm),
        letter,
        fontsize=fs,
        fontweight="bold",
        color=INK,
        ha="left",
        va="bottom",
    )


def ax_mm(
    fig: plt.Figure,
    fw_mm: float,
    fh_mm: float,
    x: float,
    y: float,
    w: float,
    h: float,
    letter: str | None = None,
    framed: bool = True,
    **kw,
) -> plt.Axes:
    """Place an Axes using top-left millimeter coordinates `(x, y, w, h)`."""
    ax = fig.add_axes(
        [float(x) / float(fw_mm), 1.0 - (float(y) + float(h)) / float(fh_mm), float(w) / float(fw_mm), float(h) / float(fh_mm)],
        **kw,
    )
    ax.set_axisbelow(True)
    ax._qg_frame = framed and ax.name == "rectilinear"
    if not framed:
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_xticks([])
        ax.set_yticks([])
    if letter:
        panel_letter(fig, fw_mm, fh_mm, x, y, letter)
    return ax


def motif_box_mm(
    fig: plt.Figure,
    fw_mm: float,
    fh_mm: float,
    x: float,
    y: float,
    w: float,
    h: float,
    letter: str | None = None,
) -> plt.Axes:
    """Create a 4-sided 0.5 pt closed frame without ticks for 3D structural motifs or schematics."""
    ax = ax_mm(fig, fw_mm, fh_mm, x, y, w, h, letter=letter, framed=True)
    ax.patch.set_facecolor("none")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(LW_FRAME)
        sp.set_edgecolor(INK)
    return ax


def frameless_body_ax_mm(
    fig: plt.Figure,
    fw_mm: float,
    fh_mm: float,
    x: float,
    y: float,
    w: float,
    h: float,
    body_xlim: Sequence[float] = (0.0, 1.0),
    full_xlim: Sequence[float] | None = None,
    body_ylim: Sequence[float] = (0.0, 1.0),
    full_ylim: Sequence[float] | None = None,
    letter: str | None = None,
) -> plt.Axes:
    """Create a frameless schematic Axes whose core physical trunk aligns 0.00 mm to `(x, y, w, h)`.

    Maps `body_xlim = (bx0, bx1)` onto `[x, x + w]` mm and `body_ylim = (by0, by1)` onto `[y + h, y]` mm
    (matching framed plot spine rails above/beside it), while expanding the invisible Axes canvas to
    `full_xlim` / `full_ylim` so peripheral arrows, periodic stubs, or strained tips overhang naturally
    without shrinking the visual body.
    """
    bx0, bx1 = float(body_xlim[0]), float(body_xlim[1])
    by0, by1 = float(body_ylim[0]), float(body_ylim[1])
    fx0, fx1 = (float(full_xlim[0]), float(full_xlim[1])) if full_xlim is not None else (bx0, bx1)
    fy0, fy1 = (float(full_ylim[0]), float(full_ylim[1])) if full_ylim is not None else (by0, by1)
    if bx1 <= bx0 or by1 <= by0:
        raise ValueError("body_xlim and body_ylim must be strictly increasing.")

    sx = float(w) / (bx1 - bx0)
    sy = float(h) / (by1 - by0)
    x_ax = float(x) - (bx0 - fx0) * sx
    w_ax = (fx1 - fx0) * sx
    y_ax = float(y) - (fy1 - by1) * sy
    h_ax = (fy1 - fy0) * sy

    ax = ax_mm(fig, fw_mm, fh_mm, x_ax, y_ax, w_ax, h_ax, letter=None, framed=False)
    ax.patch.set_facecolor("none")
    ax.set_xlim(fx0, fx1)
    ax.set_ylim(fy0, fy1)
    if letter:
        # Anchor panel letter to the visual body rail (x, y), matching framed plots in the same column
        panel_letter(fig, fw_mm, fh_mm, x, y, letter)
    return ax


def add_inset(
    ax: plt.Axes,
    bounds_frac: Sequence[float] = (0.52, 0.50, 0.44, 0.44),
    fontsize: float | None = None,
) -> plt.Axes:
    """Create a 4-sided 0.5 pt closed zoom inset with inward ticks at `inset_pt` (6 pt Times / 5 pt Arial)."""
    fs = float(fontsize if fontsize is not None else ACTIVE_STYLE["inset_pt"])
    ins = ax.inset_axes(list(bounds_frac))
    for sp in ins.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(LW_FRAME)
        sp.set_edgecolor(INK)
    ins.tick_params(
        axis="both",
        which="major",
        direction="in",
        length=1.8,
        width=LW_FRAME,
        labelsize=fs,
        pad=1.5,
        top=bool(ACTIVE_STYLE["top_right_ticks"]),
        right=bool(ACTIVE_STYLE["top_right_ticks"]),
    )
    return ins


def set_equal_in_box(
    ax: plt.Axes,
    xlim: Sequence[float],
    ylim: Sequence[float],
    w_mm: float,
    h_mm: float,
    anchor_y: str = "center",
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Enforce 1:1 physical data aspect while keeping all 4 spines 0.00 mm flush with `w_mm x h_mm`.

    Args:
        anchor_y: "center" expands y symmetrically; "bottom" allocates extra vertical span at the
                  top of the box to create clean headroom for in-panel legends or colorbars.
    """
    x0, x1 = float(xlim[0]), float(xlim[1])
    y0, y1 = float(ylim[0]), float(ylim[1])
    dx, dy = x1 - x0, y1 - y0
    if dx <= 0 or dy <= 0:
        raise ValueError(f"xlim {xlim} and ylim {ylim} must be strictly increasing.")
    target_ratio = float(w_mm) / float(h_mm)
    cur_ratio = dx / dy
    if cur_ratio < target_ratio:
        dx_new = dy * target_ratio
        xc = 0.5 * (x0 + x1)
        x0, x1 = xc - 0.5 * dx_new, xc + 0.5 * dx_new
    elif cur_ratio > target_ratio:
        dy_new = dx / target_ratio
        if anchor_y == "bottom":
            y1 = y0 + dy_new
        elif anchor_y == "top":
            y0 = y1 - dy_new
        else:
            yc = 0.5 * (y0 + y1)
            y0, y1 = yc - 0.5 * dy_new, yc + 0.5 * dy_new
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal", adjustable="box")
    return (x0, x1), (y0, y1)


def add_inpanel_colorbar(
    fig: plt.Figure,
    ax: plt.Axes,
    mappable,
    bounds: Sequence[float] = (0.54, 0.87, 0.41, 0.055),
    discrete: bool = False,
    ticks: Sequence[float] | None = None,
    label: str | None = None,
    orientation: str = "horizontal",
    fontsize: float | None = None,
):
    """Embed a self-contained colorbar inside clean in-panel headroom (leaving safe top clearance)."""
    fs = float(fontsize if fontsize is not None else ACTIVE_STYLE["inset_pt"])
    cax = ax.inset_axes(list(bounds))
    cb = fig.colorbar(mappable, cax=cax, orientation=orientation, ticks=ticks)
    if getattr(cb, "solids", None) is not None:
        cb.solids.set_rasterized(False)
    cb.outline.set_linewidth(LW_FRAME)
    cb.outline.set_edgecolor(INK)
    axis_name = "x" if orientation == "horizontal" else "y"
    if discrete:
        cb.ax.tick_params(axis=axis_name, which="both", length=0, labelsize=fs, pad=1.4)
    else:
        cb.ax.tick_params(
            axis=axis_name,
            which="major",
            direction="in",
            length=1.5,
            width=LW_FRAME,
            labelsize=fs,
            pad=1.4,
        )
        fmt = FuncFormatter(lambda val, _: uminus(f"{val:g}"))
        if orientation == "horizontal":
            cb.ax.xaxis.set_major_formatter(fmt)
        else:
            cb.ax.yaxis.set_major_formatter(fmt)
    if label:
        cb.set_label(label, fontsize=fs, labelpad=1.5, color=INK)
    return cb


def add_external_colorbar(
    fig: plt.Figure,
    fw_mm: float,
    fh_mm: float,
    host_box_mm: Sequence[float],
    mappable,
    gap_mm: float = 1.6,
    width_mm: float = 2.4,
    height_frac: float = 1.0,
    discrete: bool = False,
    ticks: Sequence[float] | None = None,
    label: str | None = None,
    fontsize: float | None = None,
):
    """Hang an external vertical colorbar to the right of `host_box_mm = (x, y, w, h)`.

    Crucially preserves `host_box_mm`'s exact width `w` and right spine `x + w`, so panels in rows
    above or below without a colorbar keep their main plot boxes 0.00 mm aligned with this panel.
    """
    hx, hy, hw, hh = (float(v) for v in host_box_mm)
    fs = float(fontsize if fontsize is not None else ACTIVE_STYLE["axis_pt"])
    ch = hh * float(height_frac)
    cy = hy + 0.5 * (hh - ch)
    cx = hx + hw + float(gap_mm)
    cax = ax_mm(fig, fw_mm, fh_mm, cx, cy, float(width_mm), ch, letter=None, framed=True)
    cax._qg_frame = False
    cb = fig.colorbar(mappable, cax=cax, orientation="vertical", ticks=ticks)
    if getattr(cb, "solids", None) is not None:
        cb.solids.set_rasterized(False)
    cb.outline.set_linewidth(LW_FRAME)
    cb.outline.set_edgecolor(INK)
    if discrete:
        cb.ax.tick_params(axis="y", which="both", length=0, labelsize=fs, pad=1.6)
    else:
        cb.ax.tick_params(
            axis="y",
            which="major",
            direction="in",
            length=1.8,
            width=LW_FRAME,
            labelsize=fs,
            pad=1.6,
        )
        cb.ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: uminus(f"{val:g}")))
    if label:
        cb.set_label(label, fontsize=fs, labelpad=2.2, color=INK)
    return cb


def add_refline(ax: plt.Axes, value: float, axis: str = "y", color: str = GREY, ls=(0, (2.5, 1.5)), zorder: int = 1):
    """Draw a 0.3 pt subordinate auxiliary/symmetry/threshold reference line."""
    fn = ax.axhline if axis == "y" else ax.axvline
    return fn(value, color=color, lw=LW_AUX, ls=ls, zorder=zorder)


def add_top_axis(
    ax: plt.Axes,
    functions: tuple | None = None,
    label: str | None = None,
    ticks: Sequence[float] | None = None,
    ticklabels: Sequence[str] | None = None,
    color: str = INK,
    labelpad: float = 4.2,
):
    """Enable a meaningful top coordinate axis with 0.5 pt inward ticks and labels.

    Use `functions=(forward, inverse)` for a derived physical scale (e.g. reduced temperature T/T_x,
    energy <-> wavelength), or leave `functions=None` to create an independent `twiny()` top axis.
    """
    fs = float(ACTIVE_STYLE["axis_pt"])
    if functions is not None:
        top_ax = ax.secondary_xaxis("top", functions=functions)
        top_ax.spines["top"].set_linewidth(LW_FRAME)
        top_ax.spines["top"].set_edgecolor(color)
    else:
        top_ax = ax.twiny()
        top_ax.xaxis.set_label_position("top")
        for side, sp in top_ax.spines.items():
            sp.set_visible(side == "top")
            sp.set_linewidth(LW_FRAME)
            if side == "top":
                sp.set_edgecolor(color)
    top_ax.tick_params(
        axis="x",
        which="major",
        top=True,
        bottom=False,
        labeltop=True,
        labelbottom=False,
        direction="in",
        length=2.5,
        width=LW_TICK,
        labelsize=fs,
        colors=color,
        pad=2.0,
    )
    top_ax.tick_params(
        axis="x",
        which="minor",
        top=True,
        bottom=False,
        direction="in",
        length=1.4,
        width=LW_TICK_MINOR,
        colors=color,
    )
    if ticks is not None:
        top_ax.set_xticks(list(ticks))
    if ticklabels is not None:
        top_ax.set_xticklabels(list(ticklabels))
    if label:
        top_ax.set_xlabel(label, fontsize=fs, labelpad=labelpad, color=color)
    return top_ax


def add_right_axis(
    ax: plt.Axes,
    functions: tuple | None = None,
    label: str | None = None,
    ticks: Sequence[float] | None = None,
    ticklabels: Sequence[str] | None = None,
    color: str = INK,
    labelpad: float = 2.6,
):
    """Enable a meaningful right coordinate axis with 0.5 pt inward ticks and labels.

    Use `functions=(forward, inverse)` for a derived y-scale, or `functions=None` to create an
    independent `twinx()` dual-observable right axis.
    """
    fs = float(ACTIVE_STYLE["axis_pt"])
    if functions is not None:
        right_ax = ax.secondary_yaxis("right", functions=functions)
        right_ax.spines["right"].set_linewidth(LW_FRAME)
        right_ax.spines["right"].set_edgecolor(color)
    else:
        right_ax = ax.twinx()
        right_ax.yaxis.set_label_position("right")
        for side, sp in right_ax.spines.items():
            sp.set_visible(side == "right")
            sp.set_linewidth(LW_FRAME)
            if side == "right":
                sp.set_edgecolor(color)
    right_ax.tick_params(
        axis="y",
        which="major",
        right=True,
        left=False,
        labelright=True,
        labelleft=False,
        direction="in",
        length=2.5,
        width=LW_TICK,
        labelsize=fs,
        colors=color,
        pad=2.0,
    )
    right_ax.tick_params(
        axis="y",
        which="minor",
        right=True,
        left=False,
        direction="in",
        length=1.4,
        width=LW_TICK_MINOR,
        colors=color,
    )
    if ticks is not None:
        right_ax.set_yticks(list(ticks))
    if ticklabels is not None:
        right_ax.set_yticklabels(list(ticklabels))
    if label:
        right_ax.set_ylabel(label, fontsize=fs, labelpad=labelpad, color=color)
    return right_ax


def plot_errorbar(ax: plt.Axes, x, y, yerr=None, xerr=None, color: str = NAVY, lw: float = LW_SECONDARY, **kw):
    """Plot error bars adhering to the 0.5 pt stroke + capsize=2 standard."""
    return ax.errorbar(
        x,
        y,
        yerr=yerr,
        xerr=xerr,
        color=color,
        lw=lw,
        elinewidth=LW_ERR,
        capsize=CAPSIZE_ERR,
        capthick=LW_ERR,
        **kw,
    )


_UNICODE_SUB_MAP: tuple[tuple[str, str], ...] = (
    ("₀", "$_0$"),
    ("₁", "$_1$"),
    ("₂", "$_2$"),
    ("₃", "$_3$"),
    ("₄", "$_4$"),
    ("₅", "$_5$"),
    ("₆", "$_6$"),
    ("₇", "$_7$"),
    ("₈", "$_8$"),
    ("₉", "$_9$"),
)


def _is_power_of_ten(text: str) -> bool:
    """Recognize displayed decade labels, including mathtext and Unicode exponents."""
    text = re.sub(r"\\(?:mathdefault|mathrm|mathbf|mathsf)|[\s${}]", "", text)
    return bool(re.fullmatch(r"10(?:\^[+−-]?\d+|[⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)", text))


def align_y_labels(
    fig: plt.Figure,
    axes: Iterable[plt.Axes] | None = None,
    *,
    title_offset_mm: float = 7.25,
    power_offset_mm: float = 4.85,
    tick_pad_pt: float = 2.0,
) -> None:
    """Align primary left y text by spine column after setting labels and limits.

    Offsets are minima. Wider ticks or multiline titles increase the shared
    clearance for that column. Pass explicit axes for a custom Matplotlib grid.
    """
    if axes is None:
        axes = [ax for ax in fig.axes if getattr(ax, "_qg_frame", False)]
    columns = {}
    for ax in axes:
        if ax.axison and ax.get_visible() and ax.yaxis.get_visible() and ax.yaxis.get_label_position() == "left":
            left = round(ax.get_position().x0 * fig.get_figwidth() / MM, 2)
            columns.setdefault(left, []).append(ax)
    if not columns:
        return

    # Resolve automatic formatters and measure individual glyph boxes at final size.
    fig.draw_without_rendering()
    px_per_mm = fig.dpi * MM
    gap = tick_pad_pt * 25.4 / 72
    for column in columns.values():
        ticks = []
        power_pad = power_offset_mm
        for ax in column:
            lo, hi = sorted(ax.get_ylim())
            for tick in ax.yaxis.get_major_ticks():
                label = tick.label1
                if not (lo <= tick.get_loc() <= hi and label.get_visible() and label.get_text()):
                    continue
                width = label.get_window_extent().width / px_per_mm
                power = _is_power_of_ten(label.get_text())
                if power:
                    power_pad = max(power_pad, width + gap)
                ticks.append((ax, tick, width, power))

        # Keep the base 10 on a common left edge even for unequal exponent widths.
        extents = dict.fromkeys(column, 0.0)
        for ax, tick, width, power in ticks:
            tick.label1.set_ha("left" if power else "right")
            tick.set_pad(power_pad * 72 * MM if power else tick_pad_pt)
            extents[ax] = max(extents[ax], power_pad if power else width + gap)

        title_pad = title_offset_mm
        for ax in column:
            title = ax.yaxis.label
            if title.get_visible() and title.get_text():
                half_width = title.get_window_extent().width / (2 * px_per_mm)
                title_pad = max(title_pad, extents[ax] + half_width + 0.5)
        for ax in column:
            if ax.get_ylabel():
                ax.yaxis.label.set_va("center")
                ax.yaxis.set_label_coords(-title_pad * px_per_mm / ax.bbox.width, 0.5)


def verify_and_save(
    fig: plt.Figure,
    stem: str | Path,
    min_pt: float | None = None,
    dpi: int = 600,
    formats: Iterable[str] = ("pdf", "svg", "png"),
    check_overlaps: bool = True,
    allow_raster_in_svg: bool = False,
    align_y: bool = True,
) -> dict[str, object]:
    """Run deterministic pre-save QA assertions and export vector + high-DPI RGB files.

    Align left y text on framed ax_mm panels before QA. Use align_y=False
    after calling align_y_labels explicitly with custom offsets.

    Raises AssertionError with actionable details if:
      - Any Matplotlib Table artist is present
      - Raw unescaped '_' appears outside $...$ math segments
      - Any visible text falls below `min_pt` (defaults to 5.5 pt Times / 4.8 pt Arial)
      - Any visible text clips outside the figure canvas
      - Any pair of visible text bounding boxes overlap (when `check_overlaps=True`)
    """
    stem_path = Path(stem)
    stem_path.parent.mkdir(parents=True, exist_ok=True)
    floor_pt = float(min_pt if min_pt is not None else (float(ACTIVE_STYLE["inset_pt"]) - 0.5))

    assert not any(ax.tables for ax in fig.axes), f"{stem_path.name}: Matplotlib table artists are forbidden."

    for art in fig.findobj(match=Text):
        txt = art.get_text()
        for bad, rep in _UNICODE_SUB_MAP:
            if bad in txt:
                txt = txt.replace(bad, rep)
                art.set_text(txt)

    if align_y:
        align_y_labels(fig)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    # Exclude out-of-range tick labels that Matplotlib suppresses during draw
    undrawn_ticks: set[Text] = set()
    for ax in fig.axes:
        xlo, xhi = sorted(ax.get_xlim())
        for tk in list(ax.xaxis.get_major_ticks()) + list(ax.xaxis.get_minor_ticks()):
            loc = tk.get_loc()
            if not (xlo - 1e-7 <= loc <= xhi + 1e-7):
                undrawn_ticks.update([tk.label1, tk.label2])
        ylo, yhi = sorted(ax.get_ylim())
        for tk in list(ax.yaxis.get_major_ticks()) + list(ax.yaxis.get_minor_ticks()):
            loc = tk.get_loc()
            if not (ylo - 1e-7 <= loc <= yhi + 1e-7):
                undrawn_ticks.update([tk.label1, tk.label2])

    vis_texts = [
        t for t in fig.findobj(Text)
        if t not in undrawn_ticks and t.get_visible() and t.get_text().strip()
    ]

    fbox = fig.bbox
    boxes = []
    for t in vis_texts:
        txt = t.get_text()
        non_math = "".join(txt.split("$")[0::2])
        assert "_" not in non_math, (
            f"{stem_path.name}: raw underscore outside math mode in {txt!r}. Use r'$..._\\mathrm{{...}}$'."
        )
        assert t.get_fontsize() >= floor_pt - 1e-6, (
            f"{stem_path.name}: text {txt!r} font size {t.get_fontsize():.2f} pt < minimum {floor_pt:.2f} pt."
        )
        wb = t.get_window_extent(renderer)
        if wb.width > 0 and wb.height > 0:
            assert (
                wb.x0 >= fbox.x0 - 2.0
                and wb.y0 >= fbox.y0 - 2.0
                and wb.x1 <= fbox.x1 + 2.0
                and wb.y1 <= fbox.y1 + 2.0
            ), f"{stem_path.name}: text {txt!r} clipped outside canvas bounds ({wb} vs {fbox})."
            boxes.append((t, wb.shrunk(0.90, 0.84)))

    if check_overlaps:
        for i in range(len(boxes)):
            t1, b1 = boxes[i]
            for j in range(i + 1, len(boxes)):
                t2, b2 = boxes[j]
                assert not b1.overlaps(b2), (
                    f"{stem_path.name}: text overlap between {t1.get_text()!r} and {t2.get_text()!r}."
                )

    written: list[str] = []
    fmt_list = [f.lower().lstrip(".") for f in formats]
    for ext in fmt_list:
        out_file = stem_path.with_suffix(f".{ext}")
        if ext in {"png", "tif", "tiff", "jpg", "jpeg"}:
            fig.savefig(out_file, dpi=dpi, facecolor="white")
        else:
            fig.savefig(out_file, facecolor="white")
        written.append(str(out_file))

    if "svg" in fmt_list:
        svg_txt = stem_path.with_suffix(".svg").read_text(encoding="utf-8")
        assert "<table" not in svg_txt, f"{stem_path.name}.svg contains a <table> element."
        if not allow_raster_in_svg:
            assert "<image" not in svg_txt, (
                f"{stem_path.name}.svg contains an embedded raster <image>; pass allow_raster_in_svg=True if intentional."
            )

    plt.close(fig)
    return {
        "stem": str(stem_path),
        "files": written,
        "checked_text_count": len(vis_texts),
        "font": ACTIVE_STYLE["font"],
        "dpi": dpi,
    }
