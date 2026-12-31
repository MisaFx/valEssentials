from http.server import ThreadingHTTPServer
import threading
from core.server import Handler
from core.config import KEY, PORT
from core.window import Window, set_icon
from core.presence import presence


def main():
    try:
        import ctypes, webview

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "valEssentials.App"
        )
        server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        threading.Thread(target=presence, daemon=True).start()
        api = Window()
        screen = webview.screens[0]
        tall = screen.height > screen.width
        size = (
            (min(screen.width - 40, 1000), screen.height - 100) if tall else (1180, 760)
        )
        api._w = webview.create_window(
            "valEssentials",
            f"http://127.0.0.1:{PORT}/?key={KEY}",
            js_api=api,
            width=size[0],
            height=size[1],
            frameless=True,
            easy_drag=False,
            background_color="#14121f",
        )
        api._w.events.shown += set_icon
        webview.start(private_mode=False)
    except Exception as e:
        import ctypes

        ctypes.windll.user32.MessageBoxW(
            0, f"valEssentials couldn't start: {e}", "valEssentials", 16
        )


if __name__ == "__main__":
    main()
