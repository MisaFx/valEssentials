from http.server import BaseHTTPRequestHandler
import json
import os
from urllib.parse import parse_qs
import socket
from urllib.parse import urlparse
from .config import HERE, KEY, LOCK, PORT
from .store import collection, shop, with_saved
from .loadout import equip, skin_detail
from .live import live
from .updates import newer
from .stats import stats


def load_page():
    def read(name):
        with open(os.path.join(HERE, "web", name), encoding="utf-8") as f:
            return f.read()

    page = read("index.html")
    return page.replace("/*styles*/", read("styles.css")).replace(
        "//script", read("app.js")
    )


PAGE = load_page()


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Handler(BaseHTTPRequestHandler):

    def send(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        url = urlparse(self.path)
        if parse_qs(url.query).get("key", [""])[0] != KEY:
            return self.send_error(403)
        if url.path == "/":
            phone = f"http://{lan_ip()}:{PORT}/?key={KEY}"
            return self.send(PAGE.replace("__PHONE__", phone), "text/html")
        if url.path == "/api/update":
            return self.send(json.dumps(newer()), "application/json")
        if url.path == "/api/skin":
            try:
                return self.send(
                    json.dumps(skin_detail(parse_qs(url.query)["id"][0])),
                    "application/json",
                )
            except Exception as e:
                return self.send(json.dumps({"error": str(e)}), "application/json")
        fn = {
            "/api/live": live,
            "/api/shop": shop,
            "/api/stats": stats,
            "/api/collection": collection,
        }.get(url.path)
        if not fn:
            return self.send_error(404)
        try:
            with LOCK:
                name = url.path.rsplit("/", 1)[1]
                data = fn() if name == "live" else with_saved(name, fn)
        except FileNotFoundError:
            data = {"error": "Start Riot Client and VALORANT, then wait a moment."}
        except Exception as e:
            data = {"error": f"Couldn't reach Riot ({e}). Retrying."}
        self.send(json.dumps(data), "application/json")

    def do_POST(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if q.get("key") != KEY or url.path != "/api/equip":
            return self.send_error(403)
        try:
            with LOCK:
                data = equip(q["id"], q["level"], q["chroma"])
        except Exception as e:
            data = {"error": f"Couldn't equip: {e}"}
        self.send(json.dumps(data), "application/json")

    def log_message(self, *args):
        pass
