"""Shared helper: load or prompt for local SolMate credentials and host.

Credentials are stored in local_credentials.json (git-ignored).
On first run the user is prompted; subsequent runs load from file.
"""

import getpass
import json
import pathlib

CREDS_FILE = pathlib.Path(__file__).parent / "local_credentials.json"
LOCAL_PORT = 9124


def load_local_credentials():
    """Return (serial, password, uri) — from file or by prompting the user.

    Only the host (e.g. 192.168.0.46) is stored; the URI is assembled here.
    """
    if CREDS_FILE.exists():
        data = json.loads(CREDS_FILE.read_text())
        uri = f"ws://{data['host']}:{LOCAL_PORT}"
        return data["serial"], data["password"], uri

    serial = input("Serial number: ")
    password = getpass.getpass("Password: ")
    host = input("SolMate host (e.g. 192.168.0.46): ").strip()

    CREDS_FILE.write_text(json.dumps({"serial": serial, "password": password, "host": host}, indent=2))
    print(f"Credentials saved to {CREDS_FILE}")
    uri = f"ws://{host}:{LOCAL_PORT}"
    return serial, password, uri
