# qgfig-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-2F3D56.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Codex_%7C_Claude_Code_%7C_Antigravity-2E9A8C.svg)](SKILL.md)
[![Vector Ready](https://img.shields.io/badge/Illustrator-Type_42_Editable_PDF%2FSVG-D9934A.svg)](references/style-and-journal-specs.md)

**`qgfig-skills`** is **DeePTB-Lab**'s cross-agent scientific figure creation, multi-panel layout refactoring, redraw, and visual QA skill for AI coding agents (**Codex**, **Claude Code**, **Antigravity**, **Gemini CLI**, **Cursor**, **OpenCode**).

It bridges **accurate data visualization in Python (Matplotlib)** with **publication-grade multi-panel layout geometry and Adobe Illustrator (AI) vector post-processing**, eliminating misaligned subplots, uneditable Type 3 outlined PDF fonts, inconsistent stroke weights, and text overlaps.

<p align="center">
  <img src="assets/showcase_composite.png" alt="qgfig-skills Visual-Body Alignment & Publication Grammar Showcase" width="88%">
</p>

> **Showcase (`examples/showcase_composite.py`)**: Notice how alignment locks strictly onto **visual bodies**—`(b)` and `(d)` share exact `0.00 mm` left and right `0.5 pt` plot spines while `(b)`'s external colorbar hangs naturally outside; `(c)` is a frameless physical schematic whose reference $L_0$ trunk aligns `0.00 mm` with `(a)`'s plot spines while compression/tension arrows and $\pm 3\%$ strained ends overhang naturally outside the alignment rail.

---

## Core Design Principles (五大排版与绘图铁律)

1. **视觉主体对齐，非主体自然悬挑 (Visual-Body Alignment, Peripheral Overhang)**
   - **有框数据图**：视觉主体是**四边闭合的 `0.5 pt` 矩形坐标框本身**（同行 `0.00 mm` 等高、同列等宽）。若上排带外置 `Colorbar` 而下排不带，**上下两排的主黑框严格等宽对齐**，绝不把无色标面板拉宽去凑色标外沿（`QG.add_external_colorbar`）。
   - **同列纵轴文字对齐**。同一列的纵轴标题沿同一条竖线居中，包括上下分栏和多行标题。普通纵轴刻度数字统一右对齐，对数轴上显示的 `0.5、1、2` 也按此规则处理。形如 `10⁻¹、10¹` 的刻度以底数 `10` 左对齐。横轴刻度仍与对应刻度线居中。
   - **子图标号靠近图框左上角**。以图框左上角为基准，字母左下锚点默认向左 `4.25 mm`、向上 `1.25 mm`。刻度、轴标题及色条均不参与定位。上下分栏取最上方图框，无框示意图取核心主体左上角。
   - **无框物理/结构/机理示意图**：视觉主体是**核心物理躯干 / 基准构型本体（如 $L_0$ 端面）**，与相邻/上方数据框左右对齐，让边缘施力小箭头、虚线短须或物理拉伸端自然悬挑在基准线之外（`QG.frameless_body_ax_mm`）。
   - **实空间 `1:1` 等比例图**：通过 `QG.set_equal_in_box` 反推数据视窗实现严格物理等比例，**`0.00 mm` 零缩框**。
2. **四边闭合框线 + 按物理语义开启朝内刻度 (Closed 4-Sided Box & Semantic Inward Ticks)**
   - 外框 `0.5 pt` 四边闭合；**单标度常规图**默认仅在**左、下轴**绘制 `0.5 pt` 朝内刻度线（`direction='in'`, 长 `2.5 pt`）与坐标数字，省去上、右无意义的镜像空刻度；**当上边框或右边框承载额外物理意义时**（如顶轴归一化温度 $T/T_x$、能量 $\leftrightarrow$ 波长换算、右轴第二物理量），**正常绘制对应上/右轴的朝内 `0.5 pt` 刻度线、数字与轴标题**（`QG.add_top_axis` / `QG.add_right_axis`），且外挂刻度标题同样不改变矩形主框的视觉主体对齐尺寸。
3. **统一字号与精细线宽层级 (Typography & Stroke Hierarchy)**
   - 默认 **Times New Roman** 纯黑 `#000000`（主标签/刻度/图例 **`8.0 pt`**，框内插图/紧凑标注 **`6.0 pt`**，粗体小写子图标号 **`8.5 pt`**，不写冗长子图小标题）；亦支持一键切换 `font="Arial"`（`7.0 pt` / `5.0 pt`）。
   - 线宽分级：主数据曲线 **`0.75–1.0 pt`**，外框/坐标轴/次曲线/刻度/误差棒 **`0.5 pt`**（`capsize=2`），辅助线/高对称线/阈值线 **`0.3 pt`**。
4. **内嵌自洽与“一图一事”逻辑重构 (In-Panel Self-Containment & Logical Reflow)**
   - 预留可控 `ylim` 顶部净空，将无边框图例与色标（离散色标 `length=0` 去毛刺）优先收进框内；超过 `10` 子图 / `4` 行的拥挤复合图按单一科学论点拆分，并将扁宽 `2×2` 曲线带重构为紧凑的 `1×4` 近正方形单行。
5. **Adobe Illustrator 无损矢量衔接与双层质检 (Editable Type 42 Vector & Dual QA Gate)**
   - 强制锁定 `pdf.fonttype = 42`、`ps.fonttype = 42`、`svg.fonttype = "none"` 与 **RGB** 色彩模式（禁 CMYK 直出防发灰），同步输出矢量 `.pdf` + `.svg` + `600 dpi` `.png`。保存前自动断言零文字重叠、零越界、零裸下划线 `_`，配合 `qgfig_cli.py audit` 与智能体视觉读图自检。

---

## Quick Installation (跨电脑 / 多智能体一键配置)

### Option 1: Ask Codex / Claude Code / Antigravity (一句话让智能体自动配好)

在新电脑打开 **Codex**（或 Claude Code / Antigravity），直接发送：

```text
帮我把 https://github.com/DeePTB-Lab/qgfig-skills 克隆到 ~/.agents/skills/qgfig-skills，并运行里面的 bash install.sh 把 qgfig-skills 全局配置给 Codex、Claude Code 和 Antigravity。
```

### Option 2: Terminal One-Liner

```bash
git clone https://github.com/DeePTB-Lab/qgfig-skills.git ~/.agents/skills/qgfig-skills
bash ~/.agents/skills/qgfig-skills/install.sh
```

`install.sh` 以 `~/.agents/skills/qgfig-skills` 为单一真源（Git 工作树），自动建立全局软链接至：
- **Antigravity**: `~/.gemini/config/skills/qgfig-skills`
- **Codex**: `~/.agents/skills/qgfig-skills` & `~/.codex/skills/qgfig-skills`
- **Claude Code**: `~/.claude/skills/qgfig-skills`
- *(若本机装有 Gemini CLI / Cursor / OpenCode，也会自动识别并建立软链接)*

### Option 3: Agent Skills CLI (`npx skills`)

```bash
npx skills add DeePTB-Lab/qgfig-skills -g -y
```

### Syncing Rule Updates Across Machines (多机同步)

```bash
git -C ~/.agents/skills/qgfig-skills pull
```

---

## Repository Structure

```text
qgfig-skills/
├── SKILL.md                              # Agent skill router & core non-negotiable rules (<100 lines)
├── README.md                             # Project overview & multi-machine installation guide
├── LICENSE                               # MIT License
├── install.sh                            # Idempotent cross-agent symlink installer
├── assets/
│   └── showcase_composite.png            # Visual-body alignment showcase preview
├── examples/
│   └── showcase_composite.py             # Reproducible 2x2 visual-body alignment showcase script
├── references/
│   ├── style-and-journal-specs.md        # Journal presets (140/160/178/180/183 mm), fonts, strokes & AI export
│   └── composite-layout-playbook.md      # Visual-body alignment, mm grid math, splitting, reflow & LaTeX floats
└── scripts/
    ├── qgfig_style.py                    # Matplotlib foundation library (setup, ax_mm, frameless_body_ax_mm, ...)
    └── qgfig_cli.py                      # CLI scaffolder (`init-script`) & deliverable auditor (`audit`)
```

---

## Usage Quick Reference

### 1. Triggering in Any Agent
Simply mention **`qgfig`** or natural requests such as `"按我的科研绘图规范重绘这张图"`, `"帮我排图/修图"`, or invoke `/qgfig-skills` directly.

### 2. Python Plotting Foundation (`scripts/qgfig_style.py`)

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("~/.agents/skills/qgfig-skills/scripts").expanduser()))
import qgfig_style as QG

QG.setup()  # Times New Roman 8 pt, 0.5 pt 4-sided box, inward left/bottom ticks, fonttype=42
fig, FW, FH = QG.new_canvas("double-160", fh_mm=52.0)

xs, w_col = QG.equal_cols(xl_mm=15.0, xr_mm=157.5, ncols=3, gutter_mm=13.0)
for idx, (x0, let) in enumerate(zip(xs, ("a", "b", "c"))):
    ax = QG.ax_mm(fig, FW, FH, x=x0, y=6.0, w=w_col, h=35.0, letter=let)
    # Plot verified data...

QG.verify_and_save(fig, "redraw_v2/fig1")
```

通过 `QG.ax_mm(..., letter="a")` 放置标号。导出时 `QG.verify_and_save()` 会自动对齐主图左侧纵轴文字。标题中心线和指数底数左边缘距左框线分别至少 `7.25 mm` 和 `4.85 mm`，普通刻度右侧间距为 `2 pt`。长刻度或多行标题需要更多空间时，同列一起调整，图框保持原位。自定义图组可先调用 `QG.align_y_labels(fig, axes=[ax_a, ax_b])`，再用 `QG.verify_and_save(fig, stem, align_y=False)` 保留手动分组。

### 3. CLI Scaffolder & Deliverable Auditor (`scripts/qgfig_cli.py`)

```bash
# Scaffold a millimeter-locked 2x3 grid script for Nature (183 mm) or default A4 (160 mm)
python3 ~/.agents/skills/qgfig-skills/scripts/qgfig_cli.py init-script \
  --preset double-160 --grid 2x3 \
  --script-out redraw_v2/plot_fig1.py \
  --output redraw_v2/fig1_meta.json

# Audit exported .pdf / .svg / .png files (verifies Type 42 fonts, RGB, >=600 DPI, zero clipping/raw '_')
python3 ~/.agents/skills/qgfig-skills/scripts/qgfig_cli.py audit \
  --figure-stem redraw_v2/out/fig1 \
  --output redraw_v2/fig1_audit.json
```

---

## License

Released under the [MIT License](LICENSE) by [DeePTB-Lab](https://github.com/DeePTB-Lab).
