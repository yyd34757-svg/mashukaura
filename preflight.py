#!/usr/bin/env python3
"""Local preflight checks for MASHUKAURA; does not contact game services."""
from __future__ import annotations
import importlib.util
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent
REQUIRED_FILES = [
    "app.py", "dashboard_server.pyc", "br_evo_game.py", "message_ids.py",
    "thunderFF_pb2.py", "BZ_pb2.py", "BZTeam_pb2.py", "templates/index.html",
    "accounts.json", "dashboard_settings.json", "deleted_uids.json",
]
REQUIRED_MODULES = {
    "httpx": "httpx",
    "aiohttp": "aiohttp",
    "orjson": "orjson",
    "requests": "requests",
    "urllib3": "urllib3",
    "google_play_scraper": "google-play-scraper",
    "Crypto": "pycryptodome",
    "protobuf_decoder": "protobuf-decoder",
    "google.protobuf": "protobuf",
}
errors = 0
print(f"MASHUKAURA preflight | Python {sys.version.split()[0]}")
if sys.version_info[:2] != (3, 13):
    print("WARN: dashboard_server.pyc is bundled for CPython 3.13; use Python 3.13.")
for name in REQUIRED_FILES:
    ok = (BASE / name).is_file()
    print(f"{'OK' if ok else 'MISSING'} file: {name}")
    errors += not ok
for module, package in REQUIRED_MODULES.items():
    ok = importlib.util.find_spec(module) is not None
    print(f"{'OK' if ok else 'MISSING'} dependency: {package}")
    errors += not ok
pyc = BASE / "dashboard_server.pyc"
if pyc.exists():
    import importlib.util
    magic_ok = pyc.read_bytes()[:4] == importlib.util.MAGIC_NUMBER
    print(f"{'OK' if magic_ok else 'WARN'} dashboard bytecode magic matches this Python: {magic_ok}")
    if not magic_ok:
        errors += 1
print("\nPreflight passed." if errors == 0 else f"\nPreflight found {errors} issue(s). Install requirements and re-check.")
print("Note: this check does not verify credentials, game-server access, API compatibility, or live match behavior.")
sys.exit(0 if errors == 0 else 1)
