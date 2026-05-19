# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Industrial cable stripping/cutting machine (电缆处理机) running on a Windows touch panel. Controls 19 motors (5 servo + 14 stepper) via Modbus RTU over RS-485. GUI is PyQt5, packaged with PyInstaller as a single `.exe`.

## Commands

```bash
# Run (development)
venv/Scripts/python.exe cableProcessMachine.py

# Build single EXE
venv/Scripts/pyinstaller.exe cableProcessMachine.spec

# Verify build entry exists
venv/Scripts/python.exe -c "import cableProcessMachine"
```

There are no tests and no linter. `tests/` contains standalone hardware experiment scripts, not unit tests.

## Architecture

```
cableProcessMachine.py          GUI + application orchestration (MainWindowV2)
├── cableProcessMachineModules.py   Hardware module classes
│   ├── TransmitModule              Belt + 4 guide rails (2 servo, 4 stepper)
│   ├── RotationalCutModule         Rotary cut unit (2 servo, 3 stepper)
│   └── VerticalCutModule           Straight cut unit (2 servo, 2 stepper)
├── motorBase.py                    Low-level drivers
│   ├── Modbus485                   RS-485 frame encoding + CRC (per-motor)
│   ├── ServoMotor                  Speed + absolute position control
│   ├── StepperMotor                Position control via pulse count
│   ├── SerialPortManager           Singleton per COM port (shared across motors)
│   └── DatabaseManager             Singleton SQLite connection
└── ui/cableProcessMachineUIV2.py   Auto-generated from Qt Designer .ui
```

**Motor connection**: `config.json` maps each motor to COM port + Modbus address. `MainWindowV2.connect_all()` reads the JSON, instantiates `ServoMotor`/`StepperMotor` objects, and attaches them to the three hardware modules.

**Threading model**: `auto_process()` starts a daemon thread (`_auto_process_worker`) that sequences the cutting steps. A `threading.Event` (`_emergency_stop`) signals abort. **CRITICAL**: the worker currently reads Qt widgets directly — see `MODIFICATION_GUIDE.md` CR-1.

**CSV parameters**: `par.csv` maps cable specs → cutting depths, guide rail positions, and feed RPMs. Selected by `comboBox_wire_type`. Loaded at startup, editable via `ParamEditorDialog`.

**Logging**: Every motor command is logged to a shared SQLite database (`database/CableUnwrapMachine.db`), one table per motor name.

## Key conventions

- RS-485 addresses are 1-indexed, Modbus function codes `0x03`/`0x04`/`0x06`/`0x10`
- Stepper positions derived from lead-screw pitch: `mm = angle / 360 * linear_travel + basic_offset`
- `linear_travel` and `basic_offset` are set per-axis in each `connect_motors()` call
- `set_speeds()` / `set_positions()` use truthiness checks (`if motor and value`) which incorrectly skip zero values — prefer `is not None`
- PyQt5 threads: never access QWidget properties from a background thread — read values in main thread before launching, pass as arguments

## Project context

- `MODIFICATION_GUIDE.md` — full audit trail: completed round 1 (11 items) + pending round 2 (13 items, CR-1 through CR-13)
- Branch `mod/code-review-20260519` preserves the post-round-1 state
- Remote `github` → `git@github.com:airleg666-dev/BOXIANJII.git`
