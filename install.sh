#!/usr/bin/env bash
# Idempotent multi-agent global installer for qgfig-skills.
# Links the canonical skill directory into Antigravity, Codex, and Claude Code
# (plus optional Gemini CLI / Cursor / OpenCode if their config roots exist).

set -euo pipefail

SKILL_NAME="qgfig-skills"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CANONICAL_PARENT="${HOME}/.agents/skills"
CANONICAL_DIR="${CANONICAL_PARENT}/${SKILL_NAME}"

mkdir -p "${CANONICAL_PARENT}"

# 1. Ensure ~/.agents/skills/qgfig-skills points to SRC_DIR (or is SRC_DIR itself)
if [[ "${SRC_DIR}" != "${CANONICAL_DIR}" ]]; then
  if [[ -L "${CANONICAL_DIR}" ]]; then
    rm -f "${CANONICAL_DIR}"
  elif [[ -e "${CANONICAL_DIR}" ]]; then
    echo "[qgfig-skills] Backing up existing ${CANONICAL_DIR} -> ${CANONICAL_DIR}.bak.$(date +%s)"
    mv "${CANONICAL_DIR}" "${CANONICAL_DIR}.bak.$(date +%s)"
  fi
  ln -s "${SRC_DIR}" "${CANONICAL_DIR}"
  echo "[OK] Linked canonical skill: ${CANONICAL_DIR} -> ${SRC_DIR}"
else
  echo "[OK] Canonical skill directory in place: ${CANONICAL_DIR}"
fi

link_agent_skill() {
  local target_parent="$1"
  local label="$2"
  local target_path="${target_parent}/${SKILL_NAME}"

  mkdir -p "${target_parent}"
  if [[ -L "${target_path}" ]]; then
    rm -f "${target_path}"
  elif [[ -e "${target_path}" ]]; then
    local bak="${target_path}.bak.$(date +%s)"
    echo "[qgfig-skills] Backing up existing ${target_path} -> ${bak}"
    mv "${target_path}" "${bak}"
  fi
  ln -s "${CANONICAL_DIR}" "${target_path}"
  echo "[OK] ${label}: ${target_path} -> ${CANONICAL_DIR}"
}

# 2. Core required agents: Antigravity + Codex + Claude Code
link_agent_skill "${HOME}/.gemini/config/skills" "Antigravity (Global)"
link_agent_skill "${HOME}/.codex/skills"         "Codex (Global)"
link_agent_skill "${HOME}/.claude/skills"        "Claude Code (Global)"

# 3. Optional agents (auto-link only if user already uses them on this machine)
if [[ -d "${HOME}/.gemini" ]]; then
  link_agent_skill "${HOME}/.gemini/skills" "Gemini CLI"
fi
if [[ -d "${HOME}/.cursor" ]]; then
  link_agent_skill "${HOME}/.cursor/skills" "Cursor"
fi
if [[ -d "${HOME}/.config/opencode" ]]; then
  link_agent_skill "${HOME}/.config/opencode/skills" "OpenCode"
fi

echo ""
echo "Done! '${SKILL_NAME}' is active globally across Antigravity, Codex, and Claude Code."
