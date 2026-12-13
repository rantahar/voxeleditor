# Voxel editor: project instructions

Project-specific rules. Global rules (rote mode, code style, environment)
come from `~/.claude/CLAUDE.md` and `~/AGENTS.md`.

## Goal

A Linux-native voxel editor, replacing a Windows voxel editor that had to run
under Wine. It is meant for designing buildable 3D objects, with AI assistance
in mind: the user earlier wrote a tool and file format for AI-assisted
buildable 3D design, and this editor should eventually serve that workflow
(details not yet in this repo; ask before assuming the format).

## Stack

- Python, pure PyPI: uv project (`.venv/`), run everything with `uv run`.
- GUI: PySide6 (Qt 6). Voxel data: numpy arrays.
- 3D rendering approach (QOpenGLWidget + PyOpenGL/moderngl, Qt3D, or other)
  is not chosen yet.
- Entry points: `uv run voxeleditor` or `uv run python -m voxeleditor`.

## Layout

- `src/voxeleditor/` — the package; `app.py` holds startup and the main
  window.
- `tests/` — pytest. Qt tests run headless: set
  `QT_QPA_PLATFORM=offscreen` before importing PySide6.

## Commands

- Tests: `uv run pytest -q`

## Learned rules (project-specific)

Format: `- **Rule.** Surprise: what happened that the user did not mean.`

(none yet)
