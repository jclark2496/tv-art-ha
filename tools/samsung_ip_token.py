#!/usr/bin/env python3
"""Get a Samsung IP Control access token, or read the backlight with one.

Usage:
  python3 tools/samsung_ip_token.py pair 192.168.1.101   # accept the prompt on the TV; saves the token
  python3 tools/samsung_ip_token.py read 192.168.1.101   # prints the current backlight (0-50)

The token is saved to ~/.config/patio-art/samsung_token (readable only by you) and never printed.
Copy it into secrets.yaml yourself. IP Remote must be on in the TV's settings. Port 1516, self-signed TLS.
"""
import http.client
import json
import os
import ssl
import sys

PORT = 1516
TOKEN_FILE = os.path.expanduser("~/.config/patio-art/samsung_token")


def rpc(host, method, params=None, timeout=100):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE  # the TV uses a self-signed certificate
    ctx.set_ciphers("DEFAULT@SECLEVEL=1")
    conn = http.client.HTTPSConnection(host, PORT, context=ctx, timeout=timeout)
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    conn.request("POST", "/", json.dumps(body), {"Content-Type": "application/json", "Accept": "application/json"})
    resp = conn.getresponse()
    return resp.status, json.loads(resp.read() or b"null")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("pair", "read"):
        sys.exit(__doc__)
    cmd, host = sys.argv[1], sys.argv[2]
    if cmd == "pair":
        print("Accept the prompt on the TV (you have about 100 seconds)...")
        status, reply = rpc(host, "createAccessToken")
        token = ((reply or {}).get("result") or {}).get("AccessToken")
        if not token:
            sys.exit(f"No token (HTTP {status}): {(reply or {}).get('error')}")
        os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
        with open(os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(token)
        print(f"Token saved to {TOKEN_FILE} ({len(token)} characters).")
    else:
        token = open(TOKEN_FILE).read().strip()
        status, reply = rpc(host, "backlightControl", {"AccessToken": token})
        print(f"HTTP {status}, backlight {((reply or {}).get('result') or {}).get('backlight')}")


if __name__ == "__main__":
    main()
