#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
printf '\n[MASHUKAURA] Installing Termux packages...\n'
pkg update -y
pkg install -y python
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
printf '\n[MASHUKAURA] Running local checks...\n'
python preflight.py
printf '\nSetup complete. Start with: bash start.sh\n'
