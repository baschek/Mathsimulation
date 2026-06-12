# Repository Guidelines

## Project Structure & Module Organization

This repository currently contains a single Python application entry point:

- `main.py` contains the CustomTkinter GUI, simulation state, transformation logic, and Matplotlib rendering.
- There is no separate `tests/`, `assets/`, or package directory yet. Add those only when the project grows enough to justify them.

Keep new code close to the feature it supports. If `main.py` becomes difficult to navigate, split it into focused modules such as `ui.py`, `simulation.py`, and `plotting.py`.

## Build, Test, and Development Commands

Run the app locally with:

```powershell
python main.py
```

Install runtime dependencies in your active Python environment before running:

```powershell
pip install customtkinter numpy matplotlib
```

There is no build step. This is a desktop Python application launched directly from source.

## Coding Style & Naming Conventions

Use Python 3 conventions and keep indentation at 4 spaces. Follow the existing style: descriptive method names in `snake_case`, constants in `UPPER_SNAKE_CASE`, and UI callbacks as instance methods on `MathSimulationApp`.

Prefer clear, small helper methods over expanding large GUI methods further. Keep color constants and shared configuration near the top of the file. Avoid broad `except: pass` in new code; catch specific exceptions where practical.

## Testing Guidelines

No automated test framework is currently configured. For now, verify changes manually by running `python main.py` and checking both `2D` and `3D` modes, matrix steps, translations, custom vectors, viewport range changes, reset behavior, and slider animation.

If adding automated tests, use `pytest` and place tests under `tests/` with names like `test_simulation.py`. Prioritize pure transformation and math helpers, since GUI rendering is harder to test reliably.

## Commit & Pull Request Guidelines

The Git history currently only has an initial commit, so there is no established project-specific convention. Use short, imperative commit messages, for example:

```text
Add viewport range validation
Extract transformation helpers
```

For pull requests, include a concise summary, manual test notes, and screenshots or screen recordings for visible UI changes. Link related issues when available and call out any dependency changes.

## Security & Configuration Tips

Do not commit virtual environments, local editor settings, generated caches, or machine-specific configuration. Keep dependency installation instructions in documentation until a formal `requirements.txt` or lockfile is added.
