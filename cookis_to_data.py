#!/usr/bin/env python3
"""
cookis_to_otp.py — Enhanced session cookie decoder + TOTP generator

Supports: Flask (zlib+itsdangerous), Django signed, generic base64 JSON.
Detects secret-like keys (otp_secret, token, flag, password, etc.)
and optionally generates live TOTP codes.

Usage:
  python cookis_to_otp.py --cookie "<value>"
  python cookis_to_otp.py --file cookies.txt
  python cookis_to_otp.py --stdin
  python cookis_to_otp.py --cookie "<value>" --out session.json --totp
"""
import argparse
import base64
import json
import sys
import zlib
from pathlib import Path

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    G, R, Y, C, X = Fore.GREEN, Fore.RED, Fore.YELLOW, Fore.CYAN, Style.RESET_ALL
except ImportError:
    G = R = Y = C = X = ""

try:
    import pyotp
    HAS_PYOTP = True
except ImportError:
    HAS_PYOTP = False


# ------------------------- core decoders -------------------------

def b64_pad(s: str) -> str:
    return s + "=" * (-len(s) % 4)


def decode_flask(cookie: str) -> dict:
    """Flask session: .<b64(zlib(json))>.<ts>.<sig>"""
    parts = cookie.strip().split(".")
    if len(parts) < 3:
        raise ValueError("Flask format: expected >=3 dot-separated parts")
    payload = parts[1] if parts[0] == "" else parts[0]
    raw = base64.urlsafe_b64decode(b64_pad(payload))
    try:
        raw = zlib.decompress(raw)
    except zlib.error:
        pass
    return json.loads(raw)


def decode_django(cookie: str) -> dict:
    """Django signed cookie: <b64json>:<ts>:<sig>"""
    parts = cookie.strip().rsplit(":", 2)
    if len(parts) != 3:
        raise ValueError("Django format: expected 3 colon-separated parts")
    raw = base64.urlsafe_b64decode(b64_pad(parts[0]))
    return json.loads(raw)


def decode_generic(cookie: str) -> dict:
    """Starlette / custom: raw b64 JSON (maybe zlib compressed)"""
    raw = base64.urlsafe_b64decode(b64_pad(cookie.strip()))
    try:
        raw = zlib.decompress(raw)
    except zlib.error:
        pass
    return json.loads(raw)


def decode_any(cookie: str):
    """Try all decoders, return (format_name, dict)."""
    for name, fn in (
        ("flask", decode_flask),
        ("django", decode_django),
        ("generic", decode_generic),
    ):
        try:
            return name, fn(cookie)
        except Exception:
            continue
    raise ValueError("Could not decode cookie with any known format")


# ------------------------- secret detection -------------------------

SECRET_HINTS = (
    "otp", "secret", "token", "flag", "password", "passwd",
    "api_key", "apikey", "key", "code", "pin", "auth",
)


def extract_secrets(data: dict) -> dict:
    out = {}
    for k, v in data.items():
        if any(h in k.lower() for h in SECRET_HINTS):
            out[k] = v
    return out


# ------------------------- TOTP -------------------------

def try_totp(secret: str) -> str | None:
    if not HAS_PYOTP:
        return None
    try:
        return pyotp.TOTP(secret).now()
    except Exception:
        # maybe base32 padding issue
        try:
            padded = secret + "=" * (-len(secret) % 8)
            return pyotp.TOTP(padded).now()
        except Exception:
            return None


# ------------------------- per-cookie processing -------------------------

def process_cookie(cookie: str, out_path: str | None = None, show_totp: bool = False):
    try:
        fmt, data = decode_any(cookie)
    except Exception as e:
        print(f"{R}[-] Decode failed: {e}{X}")
        return None

    print(f"{C}[*] Detected format: {fmt}{X}")
    print(f"{G}[+] Decoded session:{X}")
    print(json.dumps(data, indent=2, ensure_ascii=False))

    secrets = extract_secrets(data)
    if secrets:
        print(f"{Y}[!] Secret-like fields found:{X}")
        for k, v in secrets.items():
            print(f"    {G}{k}{X} = {v}")

    if show_totp:
        # try every secret-ish value as TOTP secret
        for k, v in secrets.items():
            if isinstance(v, str) and len(v) >= 16:
                code = try_totp(v)
                if code:
                    print(f"{G}[TOTP] {k} -> {code}{X}")

    if out_path:
        Path(out_path).write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"{G}[+] Saved -> {out_path}{X}")

    return data


# ------------------------- CLI -------------------------

def main():
    ap = argparse.ArgumentParser(
        description="Decode Flask/Django/generic session cookies + extract secrets/TOTP"
    )
    ap.add_argument("--cookie", help="Single cookie string")
    ap.add_argument("--file", help="File with one cookie per line")
    ap.add_argument("--stdin", action="store_true", help="Read cookies from stdin")
    ap.add_argument("--out", help="Save decoded JSON (per cookie: <out>_<n>.json)")
    ap.add_argument("--totp", action="store_true",
                    help="Try to generate live TOTP for secret-like fields (needs pyotp)")
    args = ap.parse_args()

    cookies = []
    if args.cookie:
        cookies = [args.cookie.strip()]
    elif args.file:
        p = Path(args.file)
        if not p.exists():
            print(f"{R}[-] File not found: {args.file}{X}")
            sys.exit(1)
        cookies = [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    elif args.stdin:
        cookies = [l.strip() for l in sys.stdin if l.strip()]
    else:
        ap.error("Provide --cookie, --file or --stdin")

    if args.totp and not HAS_PYOTP:
        print(f"{Y}[!] pyotp install nahi hai — TOTP skip. (pip install pyotp){X}")

    for i, c in enumerate(cookies, 1):
        print(f"\n{C}=== Cookie #{i} ==={X}")
        out = f"{args.out}_{i}.json" if args.out else None
        process_cookie(c, out, show_totp=args.totp)


if __name__ == "__main__":
    main()