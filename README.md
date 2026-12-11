# qgfig-skills

Publication-grade scientific figure creation, multi-panel layout refactoring, redraw, and automated visual QA skill for AI coding agents (**Codex**, **Claude Code**, **Antigravity**, **Gemini CLI**, **Cursor**).

Combines:
1. **Journal & Adobe Illustrator vector handoff standards**: TrueType `fonttype = 42` editable PDF/EPS/SVG text, strict `0.5 pt` closed 4-sided frames & inward left/bottom ticks, `0.75–1.0 pt` primary curves / `0.5 pt` secondary / `0.3 pt` auxiliary lines, Times New Roman `8 pt` (`6 pt` inset) default + Arial `7 pt` (`5 pt` inset) preset, RGB color mode, and `600 dpi` PNG export.
2. **Multi-panel composite layout engineering**: Millimeter-exact grid placement (`ax_mm`), unbroken outer left/right vertical rails ("横平竖直，同行等高，同列等宽"), 1-topic-per-figure logical splitting, `2×2 → 1×4` aspect-ratio reflow, `set_equal_in_box` distortion-free `1:1` real-space panels, in-panel headroom legends/colorbars, and LaTeX float-sharing parameters.

---

## Repository Layout

```text
qgfig-skills/
├── SKILL.md                              # Agent skill router & core rules
├── README.md                             # Human & agent multi-machine setup guide
├── install.sh                            # Cross-agent global symlink installer
├── .gitignore
├── references/
│   ├── style-and-journal-specs.md        # Journal widths, typography, line weights, RGB & AI export specs
│   └── composite-layout-playbook.md      # Multi-panel grid math, splitting, reflow, in-panel legends & LaTeX
└── scripts/
    ├── qgfig_style.py                    # Matplotlib style & millimeter grid foundation library
    └── qgfig_cli.py                      # Script scaffolder & PDF/SVG/PNG deliverable auditor
```

---

## Quick Install on Any New Computer

### Method 1: Ask Codex / Claude Code / Antigravity (Recommended)

Paste this single instruction to Codex (or Claude Code / Antigravity) on your other computer:

```text
帮我把 https://github.com/<YOUR_GITHUB_USERNAME>/qgfig-skills 克隆到 ~/.agents/skills/qgfig-skills，并执行里面的 bash install.sh，把 qgfig-skills 全局配置给 Codex、Claude Code 和 Antigravity。
```

### Method 2: Terminal One-Liner

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/qgfig-skills.git ~/.agents/skills/qgfig-skills
bash ~/.agents/skills/qgfig-skills/install.sh
```

### Method 3: Agent Skills CLI (`npx skills`)

```bash
npx skills add <YOUR_GITHUB_USERNAME>/qgfig-skills -g -y
```

---

## Instructions for AI Agents Installing This Repo

If a user asks you (Codex, Claude Code, Antigravity, etc.) to install or sync `qgfig-skills` on their machine:

1. If `~/.agents/skills/qgfig-skills` does not exist yet, clone this repository directly to `~/.agents/skills/qgfig-skills`. If it already exists, run `git -C ~/.agents/skills/qgfig-skills pull --ff-only`.
2. Run `bash ~/.agents/skills/qgfig-skills/install.sh`.
   - This keeps `~/.agents/skills/qgfig-skills` as the canonical Git working tree and creates/updates global symlinks in:
     - `~/.gemini/config/skills/qgfig-skills` (Antigravity global)
     - `~/.codex/skills/qgfig-skills` (Codex)
     - `~/.claude/skills/qgfig-skills` (Claude Code)
3. Verify installation by running:
   ```bash
   python3 ~/.agents/skills/qgfig-skills/scripts/qgfig_cli.py --help
   ```

---

## Syncing Updates Across Multiple Computers

Because `~/.agents/skills/qgfig-skills` is a live Git repository and all agents point to it via symlinks:

- **Push rule updates from Computer A**:
  ```bash
  cd ~/.agents/skills/qgfig-skills
  git add -A && git commit -m "Update figure rules" && git push
  ```
- **Pull updates on Computer B**:
  ```bash
  git -C ~/.agents/skills/qgfig-skills pull
  ```
  All linked agents immediately see the updated rules and scripts with zero re-installation.
