<!-- Copilot / AI agent guidance for this repository -->
# Repository overview

- Small demo repository containing two Python scripts:
  - `calc.py` — a minimal CPython script (prints "hello world").
  - `blink.py` — a MicroPython script that toggles the on-board LED (imports `machine`, `utime`).

# Big picture & intent

- This repo contains single-file examples rather than a packaged application. One script targets CPython (`calc.py`), the other targets MicroPython on embedded hardware (`blink.py`). There is no build system, test harness, or packaging in the repo.

# Quick developer workflows (explicit)

- Run `calc.py` locally with CPython:

  ```bash
  python calc.py
  ```

- Run `blink.py` on a MicroPython device:

  - Direct on-device execution (if running MicroPython interpreter locally):
    ```bash
    micropython blink.py
    ```
  - Or upload to the device (examples): use `ampy`, `rshell`, or `mpremote` to copy `blink.py` to the device filesystem, then use the REPL or a device restart to run it.

- Note: `blink.py` uses `machine.Pin` and `utime.sleep` — it will only run under MicroPython or a compatible emulator.

# Project-specific conventions and patterns

- Single-file script style: files are standalone scripts, not modules. When extending functionality, keep backward compatibility by preserving the simple top-level script behavior (so a user can still `python calc.py` or place `blink.py` on a device and run it).
- Long-running loops catch `KeyboardInterrupt` and perform explicit cleanup (see `blink.py`: `try: ... except KeyboardInterrupt: break` then `pin.off()` and a final print). Follow this pattern for device-safe shutdown.
- Use stdout `print()` statements for status messages — the repo relies on simple textual feedback rather than structured logging.

# Integration points & external requirements

- `blink.py` requires a MicroPython runtime with the `machine` module (typical on ESP/pyboard devices). There are no other repository-managed dependencies.
- If you add dependencies or tooling, document them in a top-level README and add an explicit `requirements.txt` or `pyproject.toml` so automated agents can detect them.

# When an AI agent is editing this repo — actionable rules

- Preserve platform intent: changes to `blink.py` must remain compatible with MicroPython (avoid using CPython-only stdlib features).
- Avoid adding heavy packaging or build infra unless the user requests it — the repository is intentionally minimal.
- When adding examples, follow the existing style: minimal, demonstrative snippets with clear top-level behavior and an explicit cleanup path for hardware loops.
- If adding a new script that targets a device, include a one-line run instruction in the file header comment.

# Files to inspect when making changes

- `calc.py` — single-line CPython example (start here for non-device edits).
- `blink.py` — MicroPython LED example (start here for hardware-related edits).

# Ask for clarification

If any of these runtime assumptions are incorrect (for example you use a specific deployment tool like `mpremote` or an automated upload step), tell me which tool and I will update these instructions and add example commands.
