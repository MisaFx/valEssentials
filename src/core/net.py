import base64
import json
import ssl
import time
import urllib.error
import urllib.request

CACHE = {}

PLATFORM = base64.b64encode(
    json.dumps(
        {
            "platformType": "PC",
            "platformOS": "Windows",
            "platformOSVersion": "10.0.19042.1.256.64bit",
            "platformChipset": "Unknown",
        }
    ).encode()
).decode()


def http(url, headers=None, body=None, method=None, insecure=False):
    data = None if body is None else json.dumps(body).encode()
    h = {
        "User-Agent": "valEssentials",
        "Content-Type": "application/json",
        **(headers or {}),
    }
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    ctx = ssl._create_unverified_context() if insecure else None
    with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
        return json.load(r)


def cached(key, ttl, fn):
    hit = CACHE.get(key)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    val = fn()
    CACHE[key] = (time.time(), val)
    return val


def static(path):
    return cached(
        path, 3600, lambda: http("https://valorant-api.com/v1/" + path)["data"]
    )
