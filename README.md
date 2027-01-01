# File Integrity Monitor (FIM)

A lightweight Python security tool that monitors a directory for unauthorized changes—detecting **modified**, **added**, or **deleted** files using **SHA-256 cryptographic hashing**.

## Features
- **Baseline Creation:** Scans a target folder recursively and stores every file's SHA-256 hash, size, and modification time in `baseline.json`.
- **Integrity Verification:** Compares current file hashes against the saved baseline, flags changes with a UTC timestamp, and supports JSON output (`--json`).
- **Noise Filtering & Zero External Dependencies:** Skips common ignore directories (`.git`, `__pycache__`, `.venv`, etc.) and uses only Python's standard library (`argparse`, `hashlib`, `json`, `os`, `sys`, `datetime`, `pathlib`).

## Project Structure
```text
cybersecurity-project/
├── src/
│   └── main.py
├── .gitignore
└── README.md
```

## How to Run

### Prerequisites
- Python 3.8 or higher

### Steps
1. Clone this repository:
   ```bash
   git clone [https://github.com/rakeshmukilash123-gif/cybersecurity-project.git](https://github.com/rakeshmukilash123-gif/cybersecurity-project.git)
   cd cybersecurity-project
   ```
2. Create a baseline snapshot:
   ```bash
   python src/main.py init --dir ./test_folder --baseline baseline.json
   ```
3. Verify integrity against the baseline:
   ```bash
   python src/main.py verify --dir ./test_folder --baseline baseline.json
   ```
   Optional JSON output:
   ```bash
   python src/main.py verify --dir ./test_folder --baseline baseline.json --json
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
