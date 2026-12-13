# PC Thermal Monitor

A lightweight Windows C + Python + PySide6 desktop monitor that reads real system thermal zone temperatures, calculates target fan speed percentages, logs history to SQLite and CSV, and displays live status in a desktop UI.

## How It Works

1. **C Sensor Engine (`read.c` -> `read.exe`)**
   - Uses the Windows Performance Data Helper (`<pdh.h>`) with `PdhExpandWildCardPathA` to query `\thermal zone information(*)\temperature`.
   - Converts Kelvin to Celsius, classifies the thermal level (`NORMAL`, `WARNING` at `>= 75°C`, `CRITICAL` at `>= 95°C`), and calculates a clamped `0–100%` target fan speed (`fan_pct`).
   - Outputs a single JSON line to `stdout`:
     ```json
     {"status":"NORMAL","temp":45,"fan_pct":0}
     ```

2. **Python Logger (`base.py`)**
   - Polls `read.exe` every 2 seconds and parses the JSON output.
   - Saves timestamped readings into SQLite (`data.db`, table `logs`) and appends backups to `Data.csv`.
   - Watches `stdin` in a background thread so the GUI can shut it down cleanly on exit.

3. **PySide6 Desktop GUI (`app.py`, `app.ui`, `images.ico`)**
   - Starts `base.py` as a background subprocess and polls `data.db` every 2 seconds to update `TempValue`, `StatusValue`, and `FanspeedValue`.
   - Includes a **LOGS** menu item to open the CSV log file directly.

## Requirements

- **OS:** Windows (uses Windows PDH thermal zone counters and `CREATE_NO_WINDOW`)
- **C Compiler:** GCC (e.g., MSYS2 / MinGW)
- **Python:** Python 3.10+
- **Hardware Note:** Your PC must expose Windows `Thermal Zone Information` counters (you can test in PowerShell with `typeperf -qx "Thermal Zone Information"`).

## Setup & Run

1. Install Python dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Compile the C sensor engine:
   ```powershell
   gcc read.c -lpdh -o read.exe
   ```

3. Launch the monitor:
   ```powershell
   python app.py
   ```
   Or double-click `Run.bat` (which compiles `read.exe` if missing and launches `app.py` via `pythonw`).

## Project Files

- `read.c` — C thermal sensor reader and fan-curve engine
- `base.py` — Continuous Python polling and SQLite/CSV logger
- `app.py` — PySide6 desktop frontend
- `app.ui` — Qt Designer layout for `app.py`
- `images.ico` — Window icon
- `Run.bat` — Windows launcher script
- `requirements.txt` — Python dependencies (`PySide6`)

## License

- This project's source files (`read.c`, `base.py`, `app.py`, `app.ui`, `Run.bat`) are licensed under the [MIT License](LICENSE).
- Third-party GUI dependency: uses **PySide6 / Qt** under the terms of the **LGPLv3** (installed dynamically via `requirements.txt`).

