# CLAUDE.md

## Coding Guidelines

Behavioral guidelines to reduce common LLM coding mistakes, derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876). **Tradeoff:** these bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

- State assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If 200 lines could be 50, rewrite it.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.
- Remove imports/variables/functions that YOUR changes made unused.
- Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks:

```text
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```

---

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

```text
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
