# Discord Rich Presence setup
# 1. Create an application at https://discord.com/developers/applications
# 2. Upload the logo under Rich Presence > Art Assets and name it "logo"
# 3. Put the Application ID in config.json as "discord_app_id"
# 4. Keep the Discord desktop app open with activity sharing turned on
import json
import os
import time
from .config import CONFIG, LOCK
from .riot import Riot, rank_of
from .live import find_match


def discord_id():
    return CONFIG.get("discord_app_id", "")


def send(pipe, op, payload):
    body = json.dumps(payload).encode()
    pipe.write(op.to_bytes(4, "little") + len(body).to_bytes(4, "little") + body)
    head = pipe.read(8)
    pipe.read(int.from_bytes(head[4:], "little"))


def presence():
    pipe, used, since, last = (None, "", int(time.time()), None)
    while True:
        try:
            cid = discord_id()
            if pipe and cid != used:
                pipe.close()
                pipe = None
            if cid:
                if not pipe:
                    pipe, used = (
                        open("\\\\.\\pipe\\discord-ipc-0", "r+b", buffering=0),
                        cid,
                    )
                    send(pipe, 0, {"v": 1, "client_id": cid})
                try:
                    with LOCK:
                        riot = Riot()
                        state = find_match(riot)[0] or "In menus"
                        rank = rank_of(riot, riot.me)["rank"]
                    if state != last:
                        since, last = (int(time.time()), state)
                    activity = {
                        "details": state,
                        "state": "Rank: " + rank,
                        "timestamps": {"start": since},
                        "assets": {
                            "large_image": "logo",
                            "large_text": "valEssentials",
                        },
                    }
                except Exception:
                    activity = None
                send(
                    pipe,
                    1,
                    {
                        "cmd": "SET_ACTIVITY",
                        "nonce": str(time.time()),
                        "args": {"pid": os.getpid(), "activity": activity},
                    },
                )
        except Exception:
            if pipe:
                pipe.close()
            pipe = None
        time.sleep(15)
