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
