# Journal Artboard, Typography, Line Hierarchy & Illustrator Vector Specs

This reference codifies the foundational publication parameters and Python-to-Illustrator vector handoff standards for `qgfig-skills`.

---

## 1. Core Division of Labor & Vector Editability

1. **Data Accuracy in Code, Zero Data Edits in Post-Processing**:
   - Every data-bearing element (curves, scatter points, histograms, error bars, confidence bands, atomic coordinates) **must** be computed and plotted accurately in Python/Matplotlib from verified source data. Never alter data positions manually in Adobe Illustrator (AI).
   - Set font sizes, spine widths, line widths, and tick directions directly in `pt` inside Matplotlib via `qgfig_style.py` so scripts produce 100% compliant figures on the first pass without manual rework.
2. **Mandatory Editable Font Embedding (`Type 42`)**:
   - Matplotlib defaults to `pdf.fonttype = 3`, which converts characters into uneditable outline paths when opened in Adobe Illustrator.
   - Always enforce:
     ```python
     mpl.rcParams["pdf.fonttype"] = 42       # TrueType font embedding (editable text in AI)
     mpl.rcParams["ps.fonttype"] = 42        # Editable text in EPS exports
     mpl.rcParams["svg.fonttype"] = "none"   # Keep SVG <text> nodes as live text, not paths
     ```
3. **Fast Headless Sandbox Cache**:
   - Always set `os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl")` and `matplotlib.use("Agg")` *before* `import matplotlib.pyplot` so headless environments do not rebuild font caches on every run.

---

## 2. Journal Artboard Width Presets

Always design at the **exact target physical width (in mm)** so the figure drops into LaTeX (`\includegraphics`) or journal layout at **1:1 scale (100%)** without shrinking fonts or line weights:

| Preset Key (`qgfig`) | Target Journal / Column Mode | Single-Column Width | Full / Double-Column Width | Min Readable Font | Color Mode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`double-160`** *(Default)* | General A4 / MDPI / arXiv full textwidth | `80 mm` | **`160 mm`** (`16.0 cm`) | `6 pt` | RGB |
| **`double-140` / `single-75`** | Standard two-column physics/materials (APS, PRB, ACS) | **`75 mm`** (`< 7.6 cm`) | **`140 mm`** (`14.0 cm`) | `6 pt` | RGB |
| **`nature-183` / `single-89`** | *Nature* & Nature Portfolio journals | **`89 mm`** | **`183 mm`** | `5–6 pt` | RGB |
| **`science-178` / `single-55`** | *Science* / AAAS | **`55 mm`** | **`178 mm`** | `5–6 pt` | RGB |
| **`cell-180` / `single-85`** | *Cell* Press journals | **`85 mm`** | **`180 mm`** | `5–6 pt` | RGB |

- **Height guidance**: No rigid cap up to one journal text-page height (`~205–220 mm`), but single-topic `1–2` row figures look most balanced at **`0.5×` to `0.67×` of canvas width**. Always verify the target journal's latest *Guide for Authors* before final submission.

---

## 3. Dual Typography System (Times New Roman Default + Arial Option)

All text across a manuscript's figure set must use **one unified font family** and **pure `#000000` black** (`INK = "#000000"` — never washed-out grey axis labels or ticks).

| Text Element | **Times New Roman** *(QG Default)* | **Arial / Helvetica** *(Sans-Serif Option)* | Notes |
| :--- | :--- | :--- | :--- |
| **Panel Letters (`a, b, c...`)** | **`8.5–9.0 pt` Bold** | **`8.0–8.5 pt` Bold** | Lowercase, anchored to the upper-left spine corner with a common offset of `(-4.25 mm, -1.25 mm)` |
| **Axis Labels (坐标轴主标签)** | **`8.0 pt` Regular** | **`7.0 pt` Regular** | Always include physical units in parentheses, e.g. `Distance (Å)` |
| **Tick Labels & Legends (刻度/图例)** | **`8.0 pt` Regular** *(7.3–7.5 pt allowed on ultra-dense 4-col rows)* | **`7.0 pt` Regular** | Uniform across every panel in the figure |
| **Insets & Compact In-Panel Tags** | **`6.0 pt` Regular** | **`5.0 pt` Regular** | Hard floor: never drop below `6.0 pt` (Times) / `5.0 pt` (Arial) |
| **Auxiliary / Symmetry Line Tags** | **`5.5–6.0 pt`** | **`5.0 pt`** | One step smaller than primary labels so they do not compete |

### Math & Symbol Rules
- Configure custom mathtext matching the active font (`mathtext.fontset = "custom"`, `mathtext.rm = FONT`, `mathtext.it = FONT + ":italic"`, `mathtext.bf = FONT + ":bold"`).
- **Never emit raw underscores outside math mode**: write `r"Potential $-$ $E_{\mathrm{F}}$ (eV)"`, never `"Potential - E_F (eV)"`. Non-variable subscripts (`F`, `g`, `B`, `eff`, `cut`, `max`, `min`) use upright `\mathrm{...}`.
- **Never use rare Unicode subscript glyphs** (`₀, ₁, ₂, ₃, ₄`): Times New Roman lacks several Unicode subscript glyphs, causing font-fallback warnings or tofu boxes. Always write `$_0$`, `$_2$`, `Si$_3$N$_4$`.
- **Use true minus signs**: Format negative axis ticks and annotations with `\u2212` (`−`), not ASCII hyphen `-`.

---

## 4. Strict Line-Weight & Tick Hierarchy (`pt`)

Matplotlib dimensions are natively in `pt`, matching Adobe Illustrator stroke weights 1-to-1:

| Visual Element | Matplotlib Parameter | Standard Value | Design Rationale |
| :--- | :--- | :--- | :--- |
| **4-Sided Plot Frame** | `axes.linewidth` + all 4 `axes.spines.* = True` | **`0.5 pt`** | Crisp closed rectangular frame on all 2D plots, insets & 3D motif boxes |
| **Major Ticks (Inward)** | `xtick/ytick.major.width`, `direction`, `major.size` | **`0.5 pt`**, `'in'`, **`2.5 pt`** | **Draw ticks & labels ONLY on axes carrying physical meaning**: left & bottom on standard single-scale plots (no redundant mirror ticks on unused top/right spines); **enable inward `0.5 pt` ticks + labels + axis title on top and/or right whenever that border represents a meaningful secondary/derived quantity** (e.g. reduced temperature $T/T_x$, energy $\leftrightarrow$ wavelength, dual-y observable via `QG.add_top_axis` / `QG.add_right_axis`) |
| **Minor Ticks** | `xtick/ytick.minor.width`, `minor.size` | **`0.35 pt`**, **`1.4 pt`**, `'in'` | Disable crowded log-scale minor ticks via `NullLocator()` |
| **Primary Data Curves** | `plot(..., lw=...)` / `lines.linewidth` | **`0.75–1.0 pt`** | Hero / converged / primary series stands out clearly |
| **Secondary / Comparison Curves** | `plot(..., lw=...)` | **`0.5–0.65 pt`** | Ordered by importance when plotting multiple curves |
| **Error Bars** | `errorbar(..., lw=0.5, elinewidth=0.5, capsize=2)` | **`0.5 pt`**, `capsize=2` | Matches axis frame weight cleanly |
| **Auxiliary / Reference Lines** | `axhline` / `axvline(..., lw=0.3)` | **`0.3 pt`** (dashed/dotted) | Zero lines, high-symmetry lines, parity diagonals, thresholds — visually subordinate to data |
| **Legend Box** | `legend.frameon` | **`False` (`0 pt`)** | Frameless in-panel legends avoid visual clutter (`0.5 pt` if boxed) |

---

## 5. Color Mode, Palette & Pre-Delivery Checklist

### Color & Palette Standards (`PALETTE_A`)
- **Always work and export in RGB** for journal submission. Never export submission plots directly in CMYK (CMYK dulls and greys scientific colors; print conversion happens at the publisher's production stage if needed).
- Use colorblind-considerate, low-saturation academic palettes and avoid relying solely on red-green contrast (combine color with line style or open/filled marker shapes):
  - **Structural hierarchy**: Primary `NAVY` `#2F3D56` → Intermediate `STEEL` `#5A7096` / `#7F96C0` → Baseline `SLATE` `#6F7D96` / `PALE` `#C4CCDA`
  - **Dedicated alert / threshold / violation accent**: `CORAL` `#D9696B` (light fill `#EFB3B3`) — reserved strictly for failures, threshold lines, short-contact violations, or unpassivated radicals
  - **Distinct categorical hues**: `#3B5B92` (deep blue), `#D9934A` (ochre/amber), `#2E9A8C` (teal), `#7BAE6A` (sage green), `#8B7BB8` (violet), `#D46F93` (rose), `#6DB3C8` (sky)
- Keep cross-figure color semantics **100% invariant** across an entire paper (the same material, baseline, or algorithm must keep the exact same hex color from `Fig. 1` through `Fig. N` and `SI`).

### Export & Pre-Delivery 8-Point Gate
1. **Canvas width** matches target journal column/full-width preset at 1:1 scale.
2. **Single unified font family** (`Times New Roman` default, pure `#000000` black) and consistent point-size hierarchy across all panels.
3. **Line weights** strictly follow `0.5 pt` closed 4-sided frames/ticks, `0.75–1.0 pt` primary curves (`0.5 pt` secondary), `0.3 pt` auxiliary guides.
4. **RGB color mode** verified on raster outputs.
5. **Resolution**: pure line-art PNGs **`>= 600 dpi`**; hybrid figures with embedded 3D renders/micrographs **`>= 300 dpi`** (export `600 dpi` `.png` + vector `.pdf` + `.svg` together).
6. **Editable fonts**: `pdf.fonttype = 42` & `ps.fonttype = 42` verified (zero unexpected Type 3 outlined text), zero missing glyphs.
7. **Panel letters and y text**. Verify a common letter offset from each upper-left frame corner (default `4.25 mm` left and `1.25 mm` up). Exclude surrounding text from the anchor. Check that y titles in each column share a centreline, ordinary left-axis numbers share their right edge, and `10⁻¹` and `10¹` share the left edge of `10`.
8. **Zero overlaps or boundary clipping**: no text touching curves/frames, no raw internal code IDs, and zero elements clipped at canvas edges.
