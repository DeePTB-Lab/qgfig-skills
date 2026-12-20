---
name: qgfig-skills
description: >-
  Publication-grade scientific figure creation, multi-panel layout refactoring,
  redraw, and visual QA workflow following QG's personal aesthetic and journal
  standards (Times New Roman 8 pt default, 4-sided 0.5 pt closed frames, inward
  ticks on active coordinate axes without redundant mirror ticks, millimeter-exact
  spine and y-title alignment, frame-relative panel letters, in-panel legends/colorbars, and Illustrator-editable
  Type 42 vector PDF/SVG + 600 DPI RGB PNG export). Use whenever creating, redrawing, splitting, aligning,
  auditing, or polishing academic paper main figures or Supplementary Information
  (SI) figures, or when the user mentions qgfig, 科研绘图, 论文配图, 修图, 改图,
  排图, 拆图, 重绘, 主图, or SI配图.
---

# QG Scientific Figure Design & Redraw (`qgfig-skills`)

## Overview
Produces and refactors publication-ready single and multi-panel scientific figures in Python/Matplotlib with Illustrator-editable vector output, millimeter-locked grid alignment, and automated + visual QA gates.

## Dependencies
- Python 3.10+ with `matplotlib`, `numpy`, and `Pillow` (optional `pypdf` for deep PDF font-stream inspection; run via `uv run` or `python3`).
- Compatible across **Antigravity**, **Codex**, and **Claude Code**.

## Core Non-Negotiable Rules (QG Taste Baseline)
1. **Typography**: Default **Times New Roman** (`8.0 pt` axis labels/ticks/legends, `6.0 pt` insets/annotations, pure `#000000` black). Switch to `Arial` `7.0 pt` / `5.0 pt` only when requested. Keep panel titles in the caption.
   - **Panel letters** (子图标号) use bold lowercase letters (`8.5 pt`). Anchor the lower-left of each letter to the **top-left spine corner**, with a common offset of `(-4.25 mm, -1.25 mm)` (left, up). Exclude tick labels, titles and colorbars from this anchor. Use the top box for a stacked panel and the reference body for a frameless schematic.
2. **Closed Frames, Active-Axis Inward Ticks & Line Hierarchy**: All 4 spines visible at **`0.5 pt`** (`top=bottom=left=right=True`, including 3D motif boxes and insets; only full-device 3D overview renders may omit frames). Ticks always point **inward (`direction='in'`) at `0.5 pt` (length `2.5 pt`)**:
   - **Single-scale axes (default)**: Draw ticks and labels on **left and bottom only** (`xtick.top=False, ytick.right=False`) — omit meaningless mirror ticks on unused top/right borders.
   - **Meaningful secondary / derived axes**: Whenever the top or right border carries **additional physical meaning** (e.g., reduced temperature $T/T_x$, energy $\leftrightarrow$ wavelength, or a dual-y observable via `QG.add_top_axis()` / `QG.add_right_axis()`), **draw its inward `0.5 pt` ticks, tick labels, and axis title normally** (and never strip meaningful secondary scales when redrawing existing figures).
   - **Stroke hierarchy**: Primary data curves `0.75–1.0 pt`, secondary `0.5 pt`; error bars `0.5 pt` (`capsize=2`); auxiliary/reference lines `0.3 pt`.
3. **Millimeter Grid & Visual-Body Alignment ("对齐视觉主体，非主体自然悬挑")**: Never use `tight_layout()` or `constrained_layout`, and **never align by outer text/accessory bounding boxes (`tightbbox`)**. Align strictly by each panel's **visual body**:
   - **Framed plots**: The **4-sided `0.5 pt` spine box itself** is the visual body (`0.00 mm` equal height across rows, equal box width down columns). Varying-width y-tick numbers/labels, meaningful top/right secondary-axis ticks/titles, and external `colorbar`s hang outside the spine box as non-body attachments—keep **main spine boxes** equal-width and vertically flush (`QG.add_external_colorbar()`), reserving sufficient outer/row/column margin so secondary labels never collide.
   - **Y-axis alignment** (同列纵轴文字对齐). Centre all primary y titles on one vertical line per column, including stacked plots and multiline titles. Start at `7.25 mm` left of the frame. Right-align ordinary left y-tick labels, including decimals on log axes. Left-align powers such as `10⁻¹` and `10¹` on the base `10`. Keep x ticks centred. Reserve clearance for the widest labels across each column while keeping spines fixed.
   - **Frameless schematics / molecular structures**: The **core physical trunk / reference body** (e.g., unstrained $L_0$ structure end-planes, main module body) is the visual body—align the trunk edges with adjacent/upper plot spine boxes (`QG.frameless_body_ax_mm()`), and let peripheral small force arrows (`→ / ←`), periodic continuation stubs, strained tips, or callout text overhang naturally outside the alignment rails.
   - **`1:1` real-space framed maps**: Use `QG.set_equal_in_box()` instead of bare `adjustable="box"` so boxes never shrink.
4. **In-Panel Self-Containment & Logical Reflow**: Tuck frameless legends and colorbars (discrete colorbars `length=0`) into clean `ylim` headroom inside each panel. Split overcrowded `10+` panel / `4+` row figures by scientific topic ("一图一事"), reflow wide `2×2` curve strips into compact `1×4` single rows, and never replace quantitative plots with PPT-style text cards.
5. **Editable Vector & RGB Export**: Lock `pdf.fonttype = 42`, `ps.fonttype = 42`, `svg.fonttype = "none"`, RGB color mode, and export `.pdf` + `.svg` + `600 dpi` `.png` together. Zero data alteration; purge internal code/run IDs into physical labels.

## Quick Start
Import [`scripts/qgfig_style.py`](scripts/qgfig_style.py) directly in plotting scripts:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("~/.agents/skills/qgfig-skills/scripts").expanduser()))
import qgfig_style as QG

QG.setup()  # Times New Roman 8pt, 0.5pt 4-sided box, inward left/bottom ticks, fonttype=42
fig, fw, fh = QG.new_canvas(fw_mm=160.0, fh_mm=52.0)
ax_a = QG.ax_mm(fig, fw, fh, x=14.5, y=6.0, w=65.0, h=36.0, letter="a")
ax_b = QG.ax_mm(fig, fw, fh, x=92.5, y=6.0, w=65.0, h=36.0, letter="b")
QG.verify_and_save(fig, "redraw_v2/fig1")  # Align primary y text before QA and export
```

## Utility Scripts
Run via `uv run` (preferred) or `python3` against [`scripts/qgfig_cli.py`](scripts/qgfig_cli.py):
1. **Scaffold a millimeter-grid script**:
   `uv run ~/.agents/skills/qgfig-skills/scripts/qgfig_cli.py init-script --preset double-160 --grid 2x3 --script-out redraw_v2/plot_fig1.py --output redraw_v2/fig1_meta.json`
2. **Audit exported figure files (`.pdf` / `.svg` / `.png`)**:
   `uv run ~/.agents/skills/qgfig-skills/scripts/qgfig_cli.py audit --figure-stem redraw_v2/fig1 --output redraw_v2/fig1_audit.json`

## Mandatory Workflow
1. **Read References**: Load [`references/style-and-journal-specs.md`](references/style-and-journal-specs.md) for journal widths, fonts, line widths, and Illustrator handoff rules; load [`references/composite-layout-playbook.md`](references/composite-layout-playbook.md) when designing, splitting, or aligning multi-panel figures or integrating into LaTeX.
2. **Isolate Drafts**: Write new scripts and outputs into an isolated folder (e.g., `redraw_v2/`), keeping original manuscript `figures/` untouched until user approval. For multi-figure jobs, render and review figure-by-figure unless asked to batch-process (e.g., SI plates).
3. **Programmatic + Visual QA**: Call `QG.verify_and_save()`, run `qgfig_cli.py audit`, **and visually inspect the rendered `.png`** with your file/image viewer tool to fix any legend-curve collisions or ragged spines *before* presenting to the user.

For custom grids, call `QG.align_y_labels(fig, axes=[...])` after setting limits, ticks and titles, then `QG.verify_and_save(fig, stem, align_y=False)`. Check the title centrelines, tick edges and letter offsets at final size.

## Common Mistakes
- Aligning to peripheral ornaments (stretching a lower plot box to match an upper panel's external colorbar, or fitting a schematic's outer force arrows inside the column rail so the physical trunk shrinks narrower than the plot box above it).
- Using raw underscores outside math mode (`"E_F"` instead of `r"$E_{\mathrm{F}}$"`) or Unicode subscripts (`₀`) missing in Times New Roman.
- Using `ax.set_aspect("equal", adjustable="box")` without adjusting data limits, shrinking the box below neighbor panel heights.
- Leaving `pdf.fonttype = 3` (Matplotlib default), turning text into uneditable paths in Adobe Illustrator.
