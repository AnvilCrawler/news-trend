## Interpreter Path Handling
- When `run.py` invokes external Python scripts, use an absolute, executable path.
- A symlink that points to a missing or corrupted binary causes a `Too many levels of symbolic links` error and JSON decoding failures.
- Verify the interpreter with `ls -l` and `python --version` before execution.
- Prefer the virtual‑environment Python located at `$(which python)` for dependency isolation.
