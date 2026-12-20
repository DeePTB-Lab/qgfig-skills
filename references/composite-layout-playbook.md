# Multi-Panel Composite Figure Layout & LaTeX Integration Playbook

This playbook defines the geometric layout laws, figure-splitting heuristics, millimeter coordinate math, in-panel legend/colorbar strategies, and LaTeX float-sharing parameters for `qgfig-skills`.

---

## 1. Five First-Principle Layout Laws

1. **Align Visual Bodies, Let Non-Body Ornaments Overhang ("对齐视觉主体，非主体自然悬挑")**:
   - Alignment ("横平竖直，同行等高，同列等宽") applies **strictly to each panel's visual body (视觉主体)** — NEVER to outer `tightbbox` envelopes that include axis titles, tick digits, external colorbars, or small decorative arrows!
   - **What counts as the Visual Body vs. Non-Body Attachments**:
     | Category | Elements | Alignment Rule |
     | :--- | :--- | :--- |
     | **Visual Body (Alignment Anchor)** | • **Framed data plots**: The 4-sided `0.5 pt` rectangular **spine box** itself.<br>• **Frameless physical/molecular/mechanism schematics**: The **core physical trunk / reference configuration body** (e.g., unstrained $L_0$ nanotube body & dimension end-lines, primary block body). | **The ONLY geometry locked to row top/bottom rails and column left/right rails (`0.00 mm` equal height across a row, equal body width down a column).** |
     | **Non-Body Attachments (Overhang / In-Panel)** | • Panel letters (`a, b` / `(a), (b)`), primary left/bottom axis titles & tick numbers (`0.07` vs `1.4`), and **meaningful top/right secondary-axis ticks & titles** (e.g., top `Reduced temperature` $T/T_x$ or right dual-y labels).<br>• External vertical/horizontal **colorbars** + their ticks & labels.<br>• Small directional/force **arrows (`→ / ←`)**, periodic boundary dashed stubs, slight physical elongation beyond $L_0$ (e.g. `+3%` tension), callout leader labels. | **Must NEVER push, shrink, or stretch the visual body.** Allow them to overhang naturally outside the alignment rails (increasing top canvas margin or row/column gutters as needed so secondary axis titles have clean breathing room). |
   - **Critical Corollary 1 (External Colorbar on One Row Only)**: Suppose top-right panel `b` has an external vertical colorbar on its right, while bottom-right panel `d` does not. **`d`'s right black spine MUST align with `b`'s right black spine** (so `a`, `b`, and `d` plot boxes have identical width!). Never stretch `d`'s box rightward to match `b`'s colorbar outer edge. Reserve enough right canvas margin (`~14–16 mm` right of `b`'s right spine) for the external colorbar to hang cleanly.
   - **Critical Corollary 2 (Frameless Schematic Below/Beside a Framed Plot)**: Suppose bottom-left panel `c` is a frameless nanotube/device schematic below framed plot `a`, and `c` has small compression/tension arrows (`→ ... ←`) or periodic stubs sticking out on the left and right. **Align the core physical trunk ($L_0$ body end-planes) of `c` to `a`'s left and right black spines** — let the small arrows and stubs protrude outside `[X_left, X_right]`. If you naively fit the whole cropped image (arrows included) inside `[X_left, X_right]`, the actual physical trunk will look visibly narrower and misaligned underneath `a`!
2. **Equal Row Height & Equal Column Width ("同行等高，同列等宽")**:
   - Every framed panel in the same horizontal row must share exact top and bottom spine coordinates to `0.00 mm`; frameless schematics in that row align their top/bottom visual-body bounds to the neighbor's top/bottom spines.
   - Panels stacked in the same vertical column must share exact left and right **visual-body** coordinates.
   - **Y text** shares a vertical title centreline down each column, including multiple frames within a panel. Right-align ordinary left-axis numbers. For powers of ten, align the left edges of the bases (`10⁻¹`, `10¹`). Choose by the printed label, so `0.5`, `1` and `2` still align right on a log scale.
   - **Panel letters** use the upper-left corner of the first spine box or the frameless reference body. Pass that point directly to `QG.panel_letter()`. Keep the same offset across the grid even when the widest y tick, axis title or colorbar changes.
3. **Closed 4-Sided Frames on Data Plots & Local 3D Motifs**:
   - All 2D data plots, bar charts, heatmaps, zoom insets, and small local 3D coordination-cage/bond-switch boxes use **4-sided closed `0.5 pt` frames**. Full-width or multi-state physical schematics (such as stacked unstrained/compressed/tensioned structures or 3D device assemblies) may remain frameless, anchored strictly by their visual-body trunk as in Law 1.
4. **In-Panel Self-Containment ("内嵌自洽，零悬浮附件")**:
   - Never float per-panel legends or colorbars in the dead space between rows. Reserve clean data-free headroom inside each box and place frameless legends/colorbars inside their corresponding panels. (Only a figure-wide legend shared identically by *all* panels may sit centered in a dedicated top header strip.)
5. **Zero Data Tampering & Clean Physical Naming**:
   - Preserve 100% of underlying numerical data (keep SHA-256 or value assertions when refactoring existing scripts). Replace all internal script/run identifiers (e.g., `g0_tn`, `R1-v5`, `CG004`, `Step002`) with self-explanatory physical labels (`Aligned`, `Pruned`, `5 Å`, `Step 2`).

---

## 2. Macro Splitting & Aspect-Ratio Reflow Strategy

### When to Split Overcrowded Figures ("一图一事")
- **Split** when a composite figure packs **`10+` subpanels across `4–5` rows**, OR mixes **two distinct scientific questions/scales** (e.g., local coupon screening vs whole-device response; global trajectory statistics vs local 3D bond-switching mechanism).
  - *Action*: Split into two logical figures (`3–9` panels, `1–3` rows each), re-letter each new figure starting from `a`, and update captions + body citations monotonically.
- **Do NOT Split** when isolating a few sparse panels would create low information density. **Never delete quantitative bar/scatter plots or turn them into PPT-style text cards** to fill space — instead, keep a unified high-density grid with strict symmetric alignment.
- **Supplementary Information (SI) Unification**: Avoid fragmenting `S1..SN` into `30+` tiny separate figure numbers (`S1a`, `S1b` on half-empty pages). Merge sub-boards belonging to the same `Supplementary Figure Sk` into **one unified vector plate (`S1`–`SN`)** under `~210–220 mm` height with continuous panel letters (`a, b, c...`) and one unified caption.

### Golden Aspect-Ratio Reflow (`2×2` Wide Strips → `1×4` Near-Square Row)
- **Symptom**: Placing 4 curve/distribution plots as a `2×2` grid on a `160 mm` canvas stretches each box to `> 2.2 : 1` aspect ratio (wasting right-hand whitespace) and consumes two full vertical rows.
- **Reflow**: Compress widths and slightly increase height to place all 4 panels in **one `1×4` horizontal row** (each box `~26.5–28.5 mm` wide × `28–30 mm` tall, near the `1:1` golden square ratio). Use concise 3-tick x-axes (e.g. `[1, 100, 200]`) so tick labels never collide.

---

## 3. Millimeter Grid Engineering (`ax_mm`)

**Never use `plt.tight_layout()` or `constrained_layout=True`** on multi-panel plates—variable y-tick digit widths will randomly shift spine positions across rows. Compute coordinates explicitly in millimeters from the **top-left corner**:

```python
# Standard 160 mm double-column layout geometry:
# FW = 160.0 mm | XL = 14.5 mm | XR = 157.5 mm | Active span = 143.0 mm
# Equal n-column box width with uniform gutter G:
#   W_col = ((XR - XL) - (n - 1) * G) / n
```

| Parameter | Recommended Value (`160 mm` canvas) | Purpose |
| :--- | :--- | :--- |
| **Left Outer Rail `XL`** | **`14.5–15.0 mm`** | Fits y-axis tick numbers + 1-line y-axis label + `-4.25 mm` panel letter |
| **Right Outer Rail `XR`** | **`157.5–158.5 mm`** (`FW - 2.0 mm`) | Prevents rightmost x-tick label (e.g. `200`, `1.0`) from clipping at canvas edge |
| **Column Gutter `G_x`** | **`10.5–12.5 mm`** (`0–2.5 mm` if y-ticks shared) | Accommodates adjacent panel's y-label & ticks (use `(10³)` units instead of `8000` to keep gutters tight) |
| **Row Gap `G_y`** | **`10.5–12.5 mm`** | Accommodates upper panel's x-ticks + x-label + lower panel's `-1.25 mm` overhanging letter |
| **Panel Letter Offset** | **`dx = -4.25 mm, dy = -1.25 mm`** | Snug outside top-left spine corner — never floating `-10 mm` left of y-labels, never touching the frame |

### Solving Special Alignment Traps

1. **`1:1` Physical-Aspect Spatial Maps (`set_equal_in_box`)**:
   - Calling `ax.set_aspect("equal", adjustable="box")` alone shrinks the box width or height whenever data span ratio `dx / dy` differs from `w_mm / h_mm`, breaking row/column alignment!
   - Always call `QG.set_equal_in_box(ax, xlim, ylim, w_mm, h_mm, extra_top_frac=...)`, which symmetrically (or top-biased for legend headroom) expands the narrower data window so `1 Å : 1 Å` isotropy holds **while all 4 spines remain locked at `0.00 mm` to `w_mm × h_mm`**.
2. **Two-Tier Vertically Split Subpanels**:
   - When one column stacks an upper plot and a lower strip (e.g., band gap bars over magnetic moments, or atomic slab over potential profile) alongside full-height neighbor panels of height `H_row`, enforce:
     $$H_{\text{top}} + H_{\text{gap}} + H_{\text{bot}} = H_{\text{row}}$$
     (e.g. `24.5 + 2.0 + 10.0 = 36.5 mm`) so top and bottom edges align perfectly across the row.
3. **Frameless Physical Schematics with Overhanging Arrows (`QG.frameless_body_ax_mm`)**:
   - When plotting a frameless structure/schematic in data coordinates (or displaying a rendered raster image of pixel width $W_{\text{px}}$ where the core physical trunk occupies pixels $[p_0, p_1]$ and small arrows/stubs occupy $[0, p_0)$ and $(p_1, W_{\text{px}}]$), call:
     ```python
     # Locks data interval body_xlim=(0.0, L0) strictly to column rail [x_col, x_col + w_col],
     # while expanding the invisible Axes so arrows in (-0.12*L0, 1.12*L0) overhang without clipping!
     ax_c = QG.frameless_body_ax_mm(
         fig, FW, FH, x=x_col, y=y_row, w=w_col, h=h_row,
         body_xlim=(0.0, L0), full_xlim=(-0.12 * L0, 1.12 * L0),
         body_ylim=(0.0, H0), full_ylim=(-0.05 * H0, 1.02 * H0),
         letter="c",
     )
     ```
   - Similarly, when attaching an external vertical colorbar to `ax_b` (whose column rail is `[x_col2, x_col2 + w_col]`) while `ax_d` below `ax_b` has no colorbar, keep both `ax_b` and `ax_d` at width `w_col` and call `QG.add_external_colorbar(fig, FW, FH, (x_col2, y_row1, w_col, h_row1), mappable, ...)` so `ax_b` and `ax_d` remain `0.00 mm` spine-aligned!
4. **Panels with Meaningful Secondary Top or Right Physical Scales (`QG.add_top_axis` / `QG.add_right_axis`)**:
   - Omit unused mirror ticks on plain single-scale plots, **but always draw inward `0.5 pt` ticks, tick labels, and axis titles on top or right when they convey distinct or derived physical meaning** (e.g., bottom `Temperature (K)` paired with top `Reduced temperature` $T/T_x^{\mathrm{MC}}$, photon energy paired with wavelength, or a dual-y observable).
   - Reserve extra top margin (`y_row1 >= 13.0 mm` or inter-row `G_y >= 17.5 mm`) for a top axis title, or extra column gutter (`G_x >= 16.5 mm`) / right margin for a right axis title. If a secondary tick crowds the letter, keep the frame corner as its anchor and adjust the common offset across the grid.

### Left-axis text placement

`QG.verify_and_save` aligns framed `QG.ax_mm` plots automatically. To include plain Matplotlib axes, call the helper once after finalizing limits, tick formatting and labels.

```python
QG.align_y_labels(fig, axes=[ax_a, ax_b, ax_c, ax_d],
                  title_offset_mm=7.25, power_offset_mm=4.85, tick_pad_pt=2.0)
QG.verify_and_save(fig, stem, align_y=False)
```

The helper groups axes by their left spine. It measures visible major tick labels, allows extra room for wide exponents and moves title centres together if necessary. A shared title drawn with `fig.text` must use the same centreline. Leave enough canvas margin for the text and letters. Preserve separate top and right scales, colorbars and inset labels.

---

## 4. In-Panel Legends, Colorbars & Zoom Insets

1. **Controlled `ylim` Headroom for Legends**:
   - Inspect `y_max` of plotted data and raise `ylim` upper bound by **`15%–25%`** (`0.5–0.8` decades on log axes) to create a guaranteed data-free top band. Anchor frameless legends there (`frameon=False, loc="upper left", bbox_to_anchor=(0.02, 0.98)` or `upper right` `(0.98, 0.98)`).
2. **In-Panel Colorbars**:
   - Embed via `ax.inset_axes([x0, y0, w_frac, h_frac])` inside an empty corner/headroom band, leaving clear margin below the top spine so the colorbar outline never touches the panel border.
   - **Discrete integer/categorical colorbars**: Set `cb.ax.tick_params(length=0)` to remove outward bristle ticks, center labels on color blocks, and set `cb.outline.set_linewidth(0.5)`.
   - **Continuous colorbars**: Use inward ticks (`direction="in", length=1.5, width=0.5`) and `0.5 pt` black outline.
3. **Endpoint / Core Zoom Insets**:
   - Whenever prose compares fine endpoint differences (e.g. `0.711` vs `0.948 eV/Å`) that visually overlap on a full-range axis (`0–15 eV/Å`), add a 4-sided `0.5 pt` closed `inset_axes` magnifying the endpoint window with `6.0 pt` inward ticks.

---

## 5. LaTeX Integration & Eliminating Isolated Float Pages

When integrating redesigned multi-panel figures into a LaTeX manuscript:
1. **Audit Citation Integrity**: Verify strictly monotonic first-appearance order (`Fig. 1 → Fig. 2 → ... → Fig. N`), exact panel-letter remapping across both `main.tex` and `supplementary.tex`, and exact numerical agreement (rounding precision) between prose/tables and figure annotations.
2. **Eliminate Half-Empty "Single-Figure-Per-Page" Float Pages**:
   - Default LaTeX `article.cls` thresholds (`\topfraction=0.7`, `\bottomfraction=0.3`, `\floatpagefraction=0.5`) banish any composite figure taller than `50%–70%` of `\textheight` onto an isolated float page.
   - Add float-sharing parameters to the preamble and disperse `\begin{figure}[!htb]` blocks between paragraphs (never stack multiple `figure` environments back-to-back):
     ```latex
     \captionsetup{font=small,labelfont=bf,skip=6pt}
     \setlength{\textfloatsep}{12pt plus 3pt minus 3pt}
     \setlength{\floatsep}{10pt plus 2pt minus 2pt}
     \setlength{\intextsep}{10pt plus 2pt minus 2pt}
     \renewcommand{\topfraction}{0.90}
     \renewcommand{\bottomfraction}{0.85}
     \renewcommand{\textfraction}{0.07}
     \renewcommand{\floatpagefraction}{0.86}
     \setcounter{topnumber}{2}
     \setcounter{bottomnumber}{2}
     \setcounter{totalnumber}{3}
     ```
   - Compile cleanly (`0` errors, `0` undefined `??`, `0` `Overfull \hbox`) and visually inspect rendered PDF page thumbnails to verify balanced text-figure sharing.
