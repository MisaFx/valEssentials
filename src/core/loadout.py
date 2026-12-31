from .riot import Riot
from .store import find_skin, owned


def skin_detail(sid):
    weapon, skin = find_skin(sid)
    try:
        riot = Riot()
        lv = owned(riot, "e7c63390-eda7-46e0-bb7a-a6abdacd2433")
        ch = owned(riot, "3ad1b2b2-acdb-4524-852f-954a76ddae0a")
    except Exception:
        lv, ch = (set(), set())
    mine = any((l["uuid"] in lv for l in skin["levels"]))

    def part(x, have):
        return {
            "id": x["uuid"],
            "name": x.get("displayName") or skin["displayName"],
            "owned": have,
            "icon": x.get("fullRender") or x.get("displayIcon"),
            "video": x.get("streamedVideo"),
        }

    return {
        "name": skin["displayName"],
        "weapon": weapon["displayName"],
        "mine": mine,
        "levels": [part(l, l["uuid"] in lv) for l in skin["levels"]],
        "chromas": [
            part(c, c["uuid"] in ch or (mine and i == 0))
            for i, c in enumerate(skin["chromas"])
        ],
    }


def equip(sid, level, chroma):
    d = skin_detail(sid)
    if not all(
        (
            any((x["id"] == i and x["owned"] for x in d[k]))
            for k, i in (("levels", level), ("chromas", chroma))
        )
    ):
        raise ValueError("You don't own that version.")
    riot = Riot()
    url = f"{riot.pd}/personalization/v2/players/{riot.me}/playerloadout"
    load = riot.get(url)
    gun = next((g for g in load["Guns"] if g["ID"] == find_skin(sid)[0]["uuid"]))
    gun.update(SkinID=sid, SkinLevelID=level, ChromaID=chroma)
    riot.get(
        url,
        body={
            k: load[k] for k in ("Guns", "Sprays", "Identity", "Incognito") if k in load
        },
        method="PUT",
    )
    return {"ok": True}
