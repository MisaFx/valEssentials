import urllib.error
import urllib.request
from .riot import Riot, rank_of
from .net import cached, static


def previous_players(riot, current):
    try:
        hist = cached(
            "hist" + current,
            3600,
            lambda: riot.get(
                f"{riot.pd}/match-history/v1/history/{riot.me}?startIndex=0&endIndex=3"
            )["History"],
        )
        last = next((m["MatchID"] for m in hist if m["MatchID"] != current))
        det = cached(
            "m" + last,
            86400,
            lambda: riot.get(f"{riot.pd}/match-details/v1/matches/{last}"),
        )
        return {p["subject"]: p["teamId"] for p in det["players"]}
    except Exception:
        return {}


def find_match(riot):
    for kind, state in (("core-game", "In match"), ("pregame", "Agent select")):
        try:
            mid = riot.get(f"{riot.glz}/{kind}/v1/players/{riot.me}")["MatchID"]
            return (state, mid, riot.get(f"{riot.glz}/{kind}/v1/matches/{mid}"))
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
    return (None, None, None)


def live():
    riot = Riot()
    state, mid, match = find_match(riot)
    if not match:
        return {"state": "Waiting for a match", "players": []}
    players = match.get("Players") or match["AllyTeam"]["Players"]
    names = {
        n["Subject"]: f"{n['GameName']}#{n['TagLine']}"
        for n in riot.get(
            f"{riot.pd}/name-service/v2/players",
            body=[p["Subject"] for p in players],
            method="PUT",
        )
    }
    agents = {a["uuid"]: a["displayName"] for a in static("agents")}
    mine = next((p.get("TeamID") for p in players if p["Subject"] == riot.me), None)
    before = previous_players(riot, mid)
    out = []
    for p in players:
        pid = p["Subject"]
        me = pid == riot.me
        hidden = not me and p["PlayerIdentity"].get("Incognito", False)
        out.append(
            {
                "name": "Hidden player" if hidden else names.get(pid, "Unknown"),
                "agent": agents.get((p.get("CharacterID") or "").lower(), "Picking"),
                "ally": p.get("TeamID") == mine,
                "me": me,
                "seen": not me and (not hidden) and (pid in before),
                **rank_of(riot, pid),
            }
        )
    return {"state": state, "players": out}
