#!/usr/bin/env python3
"""Send one SMS through Twilio. Usage: python3 send_sms.py <to-number> <message>

Reads TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER from .env
(next to this script) or from the environment. Standard library only.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

REQUIRED = ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER")


def load_env(path):
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 send_sms.py <to-number, e.g. +96181096039> <message>")
    to, body = sys.argv[1], sys.argv[2]

    load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
    missing = [k for k in REQUIRED if not os.environ.get(k)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)} (see .env.example)")
    sid, token, sender = (os.environ[k] for k in REQUIRED)

    request = urllib.request.Request(
        f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
        data=urllib.parse.urlencode({"To": to, "From": sender, "Body": body}).encode(),
        headers={
            "Authorization": "Basic "
            + base64.b64encode(f"{sid}:{token}".encode()).decode()
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")
        try:
            parsed = json.loads(detail)
            detail = f"{parsed.get('code')}: {parsed.get('message')}"
        except ValueError:
            pass
        sys.exit(f"Twilio rejected the message (HTTP {error.code}) {detail}")
    except urllib.error.URLError as error:
        sys.exit(f"Could not reach Twilio: {error.reason}")

    print(f"Queued: sid={result['sid']} status={result['status']} to={result['to']}")


if __name__ == "__main__":
    main()
