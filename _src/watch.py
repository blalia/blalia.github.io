#!/usr/bin/env python3
"""Watcher locale senza dipendenze: rigenera e verifica il sito al salvataggio."""

import subprocess
import sys
import time
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
WATCH_DIRS = [SRC_DIR / "templates", SRC_DIR / "data"]
WATCH_FILES = [SRC_DIR / "build.py", SRC_DIR / "verify.py"]


def snapshot() -> dict[Path, float]:
    state: dict[Path, float] = {}
    for f in WATCH_FILES:
        if f.exists():
            state[f] = f.stat().st_mtime
    for d in WATCH_DIRS:
        if d.exists():
            for p in d.rglob("*"):
                if p.is_file():
                    state[p] = p.stat().st_mtime
    return state


def run_build_and_verify() -> None:
    print("\n--- Rigenerazione in corso... ---")
    res = subprocess.run([sys.executable, str(SRC_DIR / "build.py")])
    if res.returncode != 0:
        print("Errore durante build.py", file=sys.stderr)
        return
    subprocess.run([sys.executable, str(SRC_DIR / "verify.py")])


def main() -> None:
    print("In ascolto su _src/templates/ e _src/data/ (Ctrl+C per uscire)...")
    run_build_and_verify()
    prev = snapshot()
    try:
        while True:
            time.sleep(0.8)
            curr = snapshot()
            if curr != prev:
                changed = [p.relative_to(SRC_DIR) for p in curr if curr.get(p) != prev.get(p)]
                print(f"Modifica rilevata: {', '.join(str(c) for c in changed[:5])}")
                run_build_and_verify()
                prev = snapshot()
    except KeyboardInterrupt:
        print("\nWatcher arrestato.")


if __name__ == "__main__":
    main()
