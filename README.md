# File Integrity Monitor (FIM)

A lightweight Python security tool that monitors a directory for unauthorized changes—detecting **modified**, **added**, or **deleted** files using **SHA-256 cryptographic hashing**.

## Features
- **Baseline Creation:** Scans a target folder recursively and stores every file's SHA-256 hash in `baseline.json`.
- **Integrity Verification:** Compares current file hashes against the saved baseline and flags changes with a timestamp.
- **Zero External Dependencies:** Built using only Python's standard library (`hashlib`, `json`, `os`, `datetime`).

## Project Structure
```text
cybersecurity-project/
├── src/
│   └── main.py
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
2. Run the script:
   ```bash
   python src/main.py
   ```
3. Choose an option:
   - **`1`** — Create a new baseline for a target folder (e.g., `./test_folder`).
   - **`2`** — Verify the folder's integrity against `baseline.json`.

## Example Output
```text
--- Integrity Check @ 2027-01-01 21:00:00 ---
[MODIFIED] ./test_folder/notes.txt
[ADDED]    ./test_folder/suspicious.sh
[DELETED]  ./test_folder/config.ini
```

## Disclaimer
This tool is built strictly for educational purposes and authorized local testing.
