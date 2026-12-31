import os
import subprocess
import tempfile
import urllib.request
from .config import CONFIG, HERE
from .net import cached, http


def newer():
    try:
        r = cached(
            "release",
            900,
            lambda: http(
                f"https://api.github.com/repos/{CONFIG['repo']}/releases/latest"
            ),
        )
        num = lambda v: tuple((int(x) for x in v.lstrip("v").split(".")))
        if num(r["tag_name"]) > num(CONFIG["version"]):
            setup = next(
                a["browser_download_url"]
                for a in r["assets"]
                if a["name"].endswith("Setup.exe")
            )
            return {"version": r["tag_name"], "url": setup}
    except Exception:
        pass
    return {}


def install_update():
    url = newer().get("url", "")
    if not url.startswith(f"https://github.com/{CONFIG['repo']}/releases/download/"):
        return False
    path = os.path.join(tempfile.gettempdir(), "valEssentials-Update.exe")
    urllib.request.urlretrieve(url, path)
    subprocess.Popen(f'"{path}" /S /D={HERE}')
    return True
