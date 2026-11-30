# MASHUKAURA — BR EVO Dashboard

## Requirements
- Python 3.13 (the bundled `dashboard_server.pyc` was compiled for CPython 3.13)
- Internet access for installing Python packages and connecting to the configured game services

## Install (Termux)
```bash
pkg update
pkg install python unzip -y
cd /storage/emulated/0/MASHUKAURA/MASHUKAURA
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

If Android storage is not accessible yet, run `termux-setup-storage` once and allow access.

Keep `app.py`, `dashboard_server.pyc`, `br_evo_game.py`, `message_ids.py`, the protobuf files, JSON settings, and `templates/` together in this folder.

## Notes
- `dashboard_server.pyc` is a Python 3.13 compiled module. It is intentionally included because the original project archive did not contain its Python source file.
- First startup may require valid account/configuration data and working network access. Runtime behavior against external services cannot be guaranteed by a local syntax/import check.

## Lone Wolf select fix (2026-11-30)

Problem: Lone Wolf code (`functional_lone_wolf`) chilo kintu select kora jeto na — dui karone:
1. Dashboard-e sudhu BR EVO / Auto / None button chilo, Lone Wolf option chilo na.
2. `run_account_worker()` shob somoy sudhu BR EVO chalato; Lone Wolf worker-ke keu call korto na.

Fix (3 ta file change):
- `dashboard_server.pyc` — "Match Mode — All" dropdown-e 🐺 Lone Wolf, ⚔ BR, 🎯 LW Headshot button add kora hoyeche. Account card-er badge-e click korle mode cycle hobe: BR EVO → Lone Wolf → BR → LW Headshot.
- `app.py` — `run_account_worker()` ekhon dashboard theke select kora mode onujayi worker chalabe (LONE_WOLF / BR / LW_HS → `functional_lone_wolf`, BR_EVO → `functional_br_evo`). Choloman bot-e mode bodle ~2 second-e notun mode-e switch hobe, bot restart lagbe na.
- `templates/index.html` — Add Account modal + prottek account card-e Mode select, ar sobar jonno "Match Mode — All" button add kora hoyeche.

Bebhar: purono folder-er `app.py`, `dashboard_server.pyc` ar `templates/index.html` — ei 3 ta file notun diye replace kore bot restart din. Dashboard-e "Match Mode — All" theke 🐺 Lone Wolf select korun.

## AUTO mode auto-switch (2026-11-30, update)

AUTO mode-er rule: shudhu level 2 -> BR, baki shob level -> Lone Wolf. Age level
barle (jemon 2 -> 3) nije theke mode bodolto na — Auto abar click korte hoto.
Ekhon `app.py` proti 30s-e level check kore nije theke switch kore dey:
2 lvl-er ID 3 lvl hole choloman match shesh howar por porer search theke
Lone Wolf khelbe. **User-er rule: je mode-i select kora thakuk, 3 lvl holei
Lone Wolf-e jabe** — manual mode-e (BR / BR EVO / LW Headshot select korleo)
3 lvl-er niche select kora mode-i thakbe, 3 lvl hole nije theke Lone Wolf
hoye jabe.

## BR EVO Match Manager (manual administration)

This add-on manages BR EVO match schedules, player lists, statuses, and result notes. It does **not** automate in-game play, exploit game protocols, or farm XP.

Run separately from the game client/dashboard:

```bash
export MATCH_MANAGER_TOKEN='choose-a-long-private-token'
python match_manager.py
```

Open `http://127.0.0.1:8765`. Enter the token in the page if configured. Keep the service on localhost unless you have secured your hosting/network.
