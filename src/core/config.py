import json
import os
import secrets
import threading

PORT = 8765

LOCAL = os.environ.get("LOCALAPPDATA", "")

KEYFILE = os.path.join(os.path.expanduser("~"), ".valessentials_key")

if not os.path.exists(KEYFILE):
    with open(KEYFILE, "w") as f:
        f.write(secrets.token_urlsafe(16))

with open(KEYFILE) as f:
    KEY = f.read().strip()

LOCK = threading.Lock()

VP = "85ad13f7-3d1b-5128-9eb2-7cd8ee0b5741"

RAD = "e59aa87c-4cbf-517a-5983-6e81511be9b7"

KC = "85ca954a-41f2-ce94-9b45-8ca3dd39a00d"

HOME = os.path.expanduser("~")

DISCORD_FILE = os.path.join(HOME, ".valessentials_discord")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(HERE, "config.json"), encoding="utf-8") as f:
    CONFIG = json.load(f)
