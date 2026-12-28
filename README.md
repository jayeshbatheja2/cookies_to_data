# 🍪 Cookies to OTP

**Session Cookie Decoder & TOTP Analyzer**

Cookies to OTP is a Python-based security research tool designed to analyze supported session cookie formats, decode their payloads, identify sensitive fields, and optionally generate TOTP codes.

### Features

- Flask session cookie decoding
- Django signed cookie payload decoding
- Generic Base64 JSON decoding
- Zlib decompression support
- Detection of secret-like fields
- Optional TOTP code generation
- Single cookie, file, and stdin input
- Export decoded session data to JSON

### Supported Formats

| Format | Support |
|---|---|
| Flask | Yes |
| Django | Yes |
| Generic Base64 JSON | Yes |
| Zlib compressed JSON | Yes |

### Requirements

```bash
pip install pyotp colorama
```

### Usage

**1. Analyze a single cookie**

```bash
python cookis_to_otp.py --cookie "COOKIE_VALUE"
```

**2. Analyze cookies from a file**

```bash
python cookis_to_otp.py --file cookies.txt
```

**3. Read cookies from stdin**

```bash
python cookis_to_otp.py --stdin
```

**4. Generate TOTP and export JSON**

```bash
python cookis_to_otp.py --cookie "COOKIE_VALUE" --out session --totp
```

### Output

The tool can display:
- Detected cookie format
- Decoded session payload
- Secret-like fields
- Generated TOTP codes (when supported)
- JSON export

### Security Notice

Use this tool only on session cookies that you own or are explicitly authorized to analyze. Session cookies may contain authentication credentials and sensitive information. Never publish real cookies, secrets, or decoded session data.

### Disclaimer

This project is intended for educational purposes, authorized penetration testing, CTF challenges, and security research.

**Author:** Jayesh Batheja
