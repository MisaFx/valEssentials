import json
import os
import time
from .riot import Riot, rank_of
from .net import cached, static


def stats():
    riot = Riot()
    hist = riot.get(
        f"{riot.pd}/match-history/v1/history/{riot.me}?startIndex=0&endIndex=20"
    )["History"]
    art = {m["mapUrl"]: m.get("listViewIcon") for m in static("maps")}
    maps = {m["mapUrl"]: m["displayName"] for m in static("maps")}
    agents = {a["uuid"]: a for a in static("agents")}
    guns = {w["uuid"]: w for w in static("weapons")}
    out, card = ([], None)
    for h in hist:
        mid = h["MatchID"]
        d = cached(
            "m" + mid,
            86400,
            lambda: riot.get(f"{riot.pd}/match-details/v1/matches/{mid}"),
        )
        me = next((p for p in d["players"] if p["subject"] == riot.me))
        card = card or me.get("playerCard")
        st = me.get("stats") or {}
        team = next(
            (t for t in d.get("teams") or [] if t["teamId"] == me["teamId"]), None
        )
        agent = agents.get((me.get("characterId") or "").lower(), {})
        m = {
            "id": mid,
            "ts": d["matchInfo"]["gameStartMillis"],
            "art": art.get(d["matchInfo"]["mapId"]),
            "map": maps.get(d["matchInfo"]["mapId"], "Unknown map"),
            "queue": (d["matchInfo"].get("queueID") or "custom").title(),
            "when": time.strftime(
                "%d %b %H:%M", time.localtime(d["matchInfo"]["gameStartMillis"] / 1000)
            ),
            "agent": agent.get("displayName", "Unknown"),
            "icon": agent.get("displayIcon"),
            "won": bool(team and team["won"]),
            "result": "-",
            "k": st.get("kills", 0),
            "d": st.get("deaths", 0),
            "a": st.get("assists", 0),
            "score": st.get("score", 0),
            "rounds": st.get("roundsPlayed", 0),
            "dmg": 0,
            "head": 0,
            "shots": 0,
            "weapons": {},
        }
        if team:
            m["result"] = (
                f"{team['roundsWon']}:{team['roundsPlayed'] - team['roundsWon']}"
            )
        for r in d.get("roundResults") or []:
            for ps in r["playerStats"]:
                mine = ps["subject"] == riot.me
                if mine:
                    for x in ps.get("damage") or []:
                        m["dmg"] += x["damage"]
                        m["head"] += x["headshots"]
                        m["shots"] += x["headshots"] + x["bodyshots"] + x["legshots"]
                for k in ps.get("kills") or []:
                    if not mine and k["victim"] != riot.me:
                        continue
                    gun = guns.get(
                        (k["finishingDamage"].get("damageItem") or "").lower()
                    )
                    if gun:
                        w = m["weapons"].setdefault(
                            gun["displayName"],
                            {"k": 0, "d": 0, "icon": gun["displayIcon"]},
                        )
                        w["k" if mine else "d"] += 1
        out.append(m)
    mmr = riot.get(f"{riot.pd}/mmr/v1/players/{riot.me}")
    seasons = ((mmr.get("QueueSkills") or {}).get("competitive") or {}).get(
        "SeasonalInfoBySeasonID"
    ) or {}
    best = max(
        (int(t) for s in seasons.values() for t in s.get("WinsByTier") or {}), default=0
    )
    info = next(
        (t for t in static("competitivetiers")[-1]["tiers"] if t["tier"] == best), {}
    )
    n = riot.get(f"{riot.pd}/name-service/v2/players", body=[riot.me], method="PUT")[0]
    return {
        "matches": remember(riot.me, out),
        "profile": {
            "name": n["GameName"],
            "card": (
                f"https://media.valorant-api.com/playercards/{card}/smallart.png"
                if card
                else None
            ),
            "current": rank_of(riot, riot.me),
            "peak": {
                "rank": (info.get("tierName") or "Unranked").title(),
                "icon": info.get("smallIcon"),
            },
        },
    }


def remember(puuid, matches):
    path = os.path.join(os.path.expanduser("~"), f".valessentials_history_{puuid}.json")
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    old.update({m["id"]: m for m in matches})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(old, f)
    return sorted(old.values(), key=lambda m: m["ts"], reverse=True)
