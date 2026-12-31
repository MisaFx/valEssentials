import json
import os
import time
from .config import HOME, KC, RAD, VP
from .riot import Riot
from .net import cached, static


def catalog():

    def build():
        tiers = {t["uuid"]: t for t in static("contenttiers")}
        out = {}
        for skin in static("weapons/skins"):
            t = tiers.get(skin.get("contentTierUuid"), {})
            info = {
                "id": skin["uuid"],
                "name": skin["displayName"],
                "tier": t.get("devName", ""),
                "color": "#" + t["highlightColor"][:6] if t else None,
                "icon": skin["levels"][0].get("displayIcon") or skin.get("displayIcon"),
            }
            for part in skin["levels"] + skin["chromas"]:
                out[part["uuid"]] = info
        for b in static("buddies"):
            for part in [b] + b["levels"]:
                out[part["uuid"]] = {"name": b["displayName"], "icon": b["displayIcon"]}
        for path, field in (
            ("sprays", "fullTransparentIcon"),
            ("playercards", "largeArt"),
            ("playertitles", ""),
        ):
            for x in static(path):
                out[x["uuid"]] = {
                    "name": x.get("titleText") or x["displayName"],
                    "icon": x.get(field) or x.get("displayIcon"),
                }
        return out

    return cached("catalog", 3600, build)


def item(iid, cost=None):
    x = dict(catalog().get(iid) or {"name": "Item", "icon": None})
    if cost:
        cur, price = next(iter(cost.items()))
        x.update(price=price, cur={VP: "VP", RAD: "RP", KC: "KC"}.get(cur, ""))
    return x


def shop():
    riot = Riot()
    f = riot.get(f"{riot.pd}/store/v3/storefront/{riot.me}", body={}, method="POST")
    money = riot.get(f"{riot.pd}/store/v1/wallet/{riot.me}")["Balances"]
    panel = f["SkinsPanelLayout"]
    acc = f.get("AccessoryStore") or {}
    names = {b["uuid"]: b["displayName"] for b in static("bundles")}
    night = []
    for o in (f.get("BonusStore") or {}).get("BonusStoreOffers", []):
        x = item(o["Offer"]["Rewards"][0]["ItemID"], o["DiscountCosts"])
        x["off"] = round(o["DiscountPercent"])
        night.append(x)
    bundles = []
    for b in (f.get("FeaturedBundle") or {}).get("Bundles", []):
        items = [
            item(i["Item"]["ItemID"], {VP: i["DiscountedPrice"]}) for i in b["Items"]
        ]
        bundles.append(
            {
                "name": names.get(b["DataAssetID"], "Bundle"),
                "items": items,
                "price": sum((i["DiscountedPrice"] for i in b["Items"])),
                "seconds": b["DurationRemainingInSeconds"],
            }
        )
    return {
        "wallet": {
            "vp": money.get(VP, 0),
            "kc": money.get(KC, 0),
            "rad": money.get(RAD, 0),
        },
        "daily": [
            item(o["OfferID"], o["Cost"]) for o in panel["SingleItemStoreOffers"]
        ],
        "seconds": panel["SingleItemOffersRemainingDurationInSeconds"],
        "acc": [
            item(o["Offer"]["Rewards"][0]["ItemID"], o["Offer"]["Cost"])
            for o in acc.get("AccessoryStoreOffers", [])
        ],
        "accSeconds": acc.get("AccessoryStoreRemainingDurationInSeconds", 0),
        "night": night,
        "bundles": bundles,
    }


def collection():
    riot = Riot()
    types = {
        "Skins": "e7c63390-eda7-46e0-bb7a-a6abdacd2433",
        "Buddies": "dd3bf334-87f3-40bd-b043-682a57a8dc3a",
        "Sprays": "d5f120f8-ff8c-4aac-92ea-f2b5acbe9475",
        "Cards": "3f296c07-64c3-494c-923b-fe692a4fa1bd",
        "Titles": "de7caa6b-adf7-4588-bbd1-143831e786c6",
    }
    groups = {}
    for label, tid in types.items():
        owned = riot.get(f"{riot.pd}/store/v1/entitlements/{riot.me}/{tid}").get(
            "Entitlements", []
        )
        found = {x["name"]: x for x in (catalog().get(e["ItemID"]) for e in owned) if x}
        groups[label] = [found[n] for n in sorted(found)]
    return {"groups": groups}


def with_saved(name, fn):
    path = os.path.join(HOME, f".valessentials_{name}.json")
    try:
        data = fn()
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"at": time.time(), "data": data}, f)
        return data
    except Exception:
        if not os.path.exists(path):
            raise
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
        data = old["data"]
        if name == "shop":
            data["seconds"] -= int(time.time() - old["at"])
            if data["seconds"] <= 0:
                raise
        data["saved"] = time.strftime("%d %b %H:%M", time.localtime(old["at"]))
        return data


def owned(riot, tid):
    return {
        e["ItemID"]
        for e in riot.get(f"{riot.pd}/store/v1/entitlements/{riot.me}/{tid}").get(
            "Entitlements", []
        )
    }


def find_skin(sid):
    return next(
        ((w, s) for w in static("weapons") for s in w["skins"] if s["uuid"] == sid)
    )
