# Project integration status

## Main application files

`app.py` imports `dashboard_server`, `br_evo_game`, `thunderFF_pb2`, and `message_ids`.
The dashboard module is supplied only as `dashboard_server.pyc`, not as Python source.
It was compiled for CPython 3.13 and imports `aiohttp` and `orjson` (among standard-library modules).

## Preserved but not part of the main app import path

`BZ_m.py` is retained as an auxiliary/legacy module. It imports `ZHD_s` and `ZHDTeam_pb2`,
but those two files are not present in the supplied archive. `app.py` does not import `BZ_m.py`.
That auxiliary module cannot be made fully operational without the matching missing source files.

## What local checks can establish

- Python source files compile.
- Required project files are present.
- Python dependencies are installed.
- The dashboard bytecode matches the active Python interpreter.

Local checks cannot prove that game-service endpoints, account credentials, tokens, or live API
protocols still work. Those require valid credentials and a live external connection.
