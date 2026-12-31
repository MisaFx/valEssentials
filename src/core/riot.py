import base64
import os
import re
from .config import LOCAL
from .net import PLATFORM, cached, http, static


class Riot:

    def __init__(self):
        with open(
            os.path.join(LOCAL, "Riot Games", "Riot Client", "Config", "lockfile")
        ) as f:
            _, _, port, pw, _ = f.read().split(":")
        basic = base64.b64encode(f"riot:{pw}".encode()).decode()
        t = http(
            f"https://127.0.0.1:{port}/entitlements/v1/token",
            {"Authorization": "Basic " + basic},
            insecure=True,
        )
        self.me = t["subject"]
        with open(
            os.path.join(LOCAL, "VALORANT", "Saved", "Logs", "ShooterGame.log"),
            encoding="utf-8",
            errors="ignore",
        ) as f:
            m = re.search("https://glz-(.+?)-1\\.(.+?)\\.a\\.pvp\\.net", f.read())
        if not m:
            raise RuntimeError("Open VALORANT once so your region can be detected.")
        region, shard = m.groups()
        self.pd = f"https://pd.{shard}.a.pvp.net"
        self.glz = f"https://glz-{region}-1.{shard}.a.pvp.net"
        self.h = {
            "Authorization": "Bearer " + t["accessToken"],
            "X-Riot-Entitlements-JWT": t["token"],
            "X-Riot-ClientPlatform": PLATFORM,
            "X-Riot-ClientVersion": static("version")["riotClientVersion"],
        }

    def get(self, url, **kw):
        return http(url, self.h, **kw)


def rank_of(riot, puuid):

    def fetch():
        u = (
            riot.get(f"{riot.pd}/mmr/v1/players/{puuid}").get("LatestCompetitiveUpdate")
            or {}
        )
        tiers = static("competitivetiers")[-1]["tiers"]
        tier = u.get("TierAfterUpdate", 0)
        info = next((t for t in tiers if t["tier"] == tier), {})
        return {
            "rank": (info.get("tierName") or "Unranked").title(),
            "icon": info.get("smallIcon"),
            "rr": u.get("RankedRatingAfterUpdate"),
        }

    try:
        return cached("mmr" + puuid, 300, fetch)
    except Exception:
        return {"rank": "Unavailable", "icon": None, "rr": None}
