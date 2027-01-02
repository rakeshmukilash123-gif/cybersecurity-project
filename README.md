# File Integrity Monitor (FIM)

![Verify FIM](https://github.com/rakeshmukilash123-gif/cybersecurity-project/actions/workflows/verify.yml/badge.svg)

A lightweight security tool that monitors a directory for unauthorized changes—detecting **modified**, **added**, or **deleted** files using **SHA-256 cryptographic hashing**. Includes a primary **Python** CLI, an optional zero-dependency **Go** implementation, cross-platform verification scripts (**Bash** & **PowerShell**), **Docker** support, automated **unittest** coverage, and **GitHub Actions** CI.

## Problem Statement

Unauthorized or silent modifications to critical configuration files, scripts, and binaries on local systems or development repositories often go undetected until a breach or build failure occurs. There is a need for a reliable, zero-dependency File Integrity Monitor (FIM) that recursively snapshots a target directory using SHA-256 hashes, file sizes, and modification times, and reports **added**, **modified**, and **deleted** files with UTC timestamps and optional JSON output.

## Where This Problem Statement Is Used

- **Academic & Lab Submissions:** Project reports, lab manuals, viva/demo slides, and coursework portfolios.
- **Repository Documentation:** Project overview, scope, and reproducibility notes.
- **Security Reviews & Internships:** Resume context, architecture walkthroughs, and host-based integrity monitoring notes.

## Features

- **Baseline Creation:** Scans a target folder recursively and stores every file's SHA-256 hash, size, and modification time in `baseline.json`.
- **Integrity Verification:** Compares current file hashes against the saved baseline, flags changes with a UTC timestamp, and supports JSON output (`--json`).
- **Noise Filtering & Zero External Dependencies:** Skips common ignore directories (`.git`, `__pycache__`, `.venv`, `node_modules`, etc.) and uses only standard libraries in both Python and Go.
- **Multi-Language & Cross-Platform:** Runs on Linux/macOS (`scripts/verify.sh`), Windows (`scripts/verify.ps1`), Docker (`Dockerfile`), Python (`src/main.py`), and Go (`go/main.go`).

## Project Structure

```text
cybersecurity-project/
├── .github/
│   └── workflows/
│       └── verify.yml      # GitHub Actions CI (runs unit tests + verify.sh)
├── examples/               # Sample directory used for verification and demos
├── go/
│   ├── go.mod              # Go module definition (standard library only)
│   └── main.go             # Go SHA-256 File Integrity Monitor CLI
├── scripts/
│   ├── verify.sh           # Bash verification script (Linux / macOS)
│   └── verify.ps1          # PowerShell verification script (Windows)
├── src/
│   └── main.py             # Core SHA-256 File Integrity Monitor CLI
├── tests/
│   └── test_fim.py         # Automated unittest suite
├── .gitignore
├── Dockerfile              # Containerized setup for reproducible runs
├── LICENSE
└── README.md               # Project documentation and usage guide
```

## How to Run

### Prerequisites

- **Python 3.8+** (for `src/main.py` and `tests/test_fim.py`)
- **Go 1.22+** *(optional, for `go/main.go`)*

### 1. Python CLI

```bash
git clone [https://github.com/rakeshmukilash123-gif/cybersecurity-project.git](https://github.com/rakeshmukilash123-gif/cybersecurity-project.git)
cd cybersecurity-project

# Create a baseline snapshot
python src/main.py init --dir ./examples --baseline baseline.json

# Verify integrity against the baseline
python src/main.py verify --dir ./examples --baseline baseline.json

# Optional JSON output
python src/main.py verify --dir ./examples --baseline baseline.json --json
```

### 2. Automated Verification Scripts

**Linux / macOS (Bash):**
```bash
bash scripts/verify.sh
```

**Windows (PowerShell):**
```powershell
.\scripts\verify.ps1
```

### 3. Unit Tests

```bash
python -m unittest discover -s tests -v
```

### 4. Go CLI (Optional)

```bash
cd go
go run main.go init --dir ../examples --baseline baseline.json
go run main.go verify --dir ../examples --baseline baseline.json
```

### 5. Docker

```bash
docker build -t fim-tool .
docker run --rm fim-tool --help
```

## Example Output

```text
--- Integrity Check @ 2027-01-01 21:00:00 UTC ---
[MODIFIED] notes.txt
[ADDED]    suspicious.sh
[DELETED]  config.ini
```

## Disclaimer

This tool is built strictly for educational purposes and authorized local testing.
