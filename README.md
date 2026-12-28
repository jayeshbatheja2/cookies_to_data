# 🍪 Cookies to Data

**Session Cookie Decoder & Security Analyzer**

Cookies to Data is a Python-based security research tool designed to decode and analyze supported web session cookie formats. It extracts structured session data, identifies potentially sensitive fields, and optionally generates TOTP codes when valid secrets are present.

## Features

- Flask session cookie decoding
- Django signed cookie payload decoding
- Generic Base64 JSON decoding
- Zlib decompression support
- Automatic cookie format detection
- Detection of secret-like fields
- Optional TOTP generation
- Single cookie, file, and stdin input
- JSON output export
- Colorized terminal output

## Supported Formats

| Format | Support |
|---|---|
| Flask | Yes |
| Django | Yes |
| Generic Base64 JSON | Yes |
| Zlib-compressed JSON | Yes |

## Requirements

- Python 3.10+
- pyotp (optional, for TOTP generation)
- colorama (optional, for colored output)

### Installation

```bash
pip install pyotp colorama
```

## Usage

### 1. Analyze a single cookie

```bash
python cookies_to_data.py --cookie "COOKIE_VALUE"
```

### 2. Analyze cookies from a file

```bash
python cookies_to_data.py --file cookies.txt
```

### 3. Read cookies from stdin

```bash
python cookies_to_data.py --stdin
```

### 4. Export decoded data to JSON

```bash
python cookies_to_data.py --cookie "COOKIE_VALUE" --out session
```

### 5. Generate TOTP codes

```bash
python cookies_to_data.py --cookie "COOKIE_VALUE" --totp
```

## Output

The tool can display:

- Detected cookie format
- Decoded session payload
- Potentially sensitive fields
- Generated TOTP codes (when supported)
- JSON export of decoded session data

## Use Cases

- Web application security testing
- Session cookie analysis
- CTF challenges
- Security research
- Authorized penetration testing
- Understanding cookie-based session structures

## Security Notice

Only analyze cookies that belong to you or that you are explicitly authorized to test.

Session cookies may contain authentication credentials, API tokens, and other sensitive information. Never share real cookies, decoded secrets, or session exports publicly.

## Disclaimer

This tool is intended for educational purposes, authorized security assessments, CTF challenges, and cybersecurity research.

**Author:** Jayesh Batheja

**Category:** Cybersecurity | Web Security | Session Analysis
