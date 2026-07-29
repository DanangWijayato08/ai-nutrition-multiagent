"""Convenience launcher for the Streamlit application."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    raise SystemExit(
        subprocess.call(
            [sys.executable, "-m", "streamlit", "run", str(ROOT / "app" / "main.py")],
            cwd=ROOT,
        )
    )
