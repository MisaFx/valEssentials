import os
from .config import HERE
from .updates import install_update


class Window:

    def __init__(self):
        self._w, self._max = (None, False)

    def update(self):
        try:
            if install_update():
                self._w.destroy()
                return ""
            return "No update found."
        except Exception as e:
            return f"Update failed: {e}"

    def minimize(self):
        self._w.minimize()

    def toggle(self):
        self._max = not self._max
        self._w.maximize() if self._max else self._w.restore()

    def close(self):
        self._w.destroy()


def set_icon():
    import ctypes

    u = ctypes.windll.user32
    u.FindWindowW.restype = ctypes.c_void_p
    u.LoadImageW.restype = ctypes.c_void_p
    u.SendMessageW.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    hwnd = u.FindWindowW(None, "valEssentials")
    ico = u.LoadImageW(
        None,
        os.path.join(HERE, "app.ico"),
        1,
        0,
        0,
        80,
    )
    for size in (0, 1):
        u.SendMessageW(hwnd, 128, size, ico)
