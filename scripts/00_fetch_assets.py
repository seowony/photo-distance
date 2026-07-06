#!/usr/bin/env python
"""Fetch heavy assets into $PHOTODIST_DATA_DIR (Phase 0, task 0.2).

Downloads (idempotent):
  1. brutus MIST SED grids, isochrones, and its bundled dust-map files
  2. dustmaps: SFD (envelope prior), Edenhofer 2023/24 (<= 1.25 kpc LOS prior),
     DECaPS (southern-plane LOS prior + validation)

NOTE: brutus fetch-function signatures may differ across versions (task 0.2 says
VERIFY against https://brutus.readthedocs.io). This script fails soft per item and
prints a manifest at the end so partial environments are visible at a glance.
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path


def _manifest(root: Path) -> None:
    print("\n=== asset manifest ===")
    for p in sorted(root.rglob("*")):
        if p.is_file():
            size_mb = p.stat().st_size / 1e6
            digest = ""
            if size_mb < 200:  # skip hashing very large files
                digest = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
            print(f"{size_mb:10.1f} MB  {digest:>12}  {p.relative_to(root)}")


def main() -> int:
    root_env = os.environ.get("PHOTODIST_DATA_DIR", "").strip()
    if not root_env:
        sys.exit("Set PHOTODIST_DATA_DIR first (see .env.example).")
    root = Path(root_env).expanduser()
    brutus_dir = root / "brutus"
    dust_dir = root / "dustmaps"
    brutus_dir.mkdir(parents=True, exist_ok=True)
    dust_dir.mkdir(parents=True, exist_ok=True)

    # --- 1. brutus assets -------------------------------------------------
    try:
        import brutus

        for fn_name in ("fetch_grids", "fetch_isos", "fetch_dustmaps"):
            fn = getattr(brutus, fn_name, None)
            if fn is None:
                print(f"[brutus] {fn_name} not found in this version — see docs")
                continue
            try:
                fn(target_dir=str(brutus_dir))
            except TypeError:
                fn()  # older/newer signature without target_dir
            print(f"[brutus] {fn_name} done")
    except Exception as exc:  # noqa: BLE001 — fail soft, report below
        print(f"[brutus] FAILED: {exc}\n         VERIFY API at brutus.readthedocs.io")

    # --- 2. dustmaps ------------------------------------------------------
    try:
        from dustmaps.config import config as dm_config

        dm_config["data_dir"] = str(dust_dir)
        for mod_name in ("sfd", "edenhofer2023", "decaps"):
            try:
                mod = __import__(f"dustmaps.{mod_name}", fromlist=["fetch"])
                mod.fetch()
                print(f"[dustmaps] {mod_name} done")
            except Exception as exc:  # noqa: BLE001
                print(f"[dustmaps] {mod_name} FAILED: {exc}")
    except Exception as exc:  # noqa: BLE001
        print(f"[dustmaps] FAILED to configure: {exc}")

    _manifest(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
