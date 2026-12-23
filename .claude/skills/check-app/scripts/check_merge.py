"""Drop a Star beside the central one in the running app and check that they fuse."""
import json
import sys
import time

import numpy as np
from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

URL = "ws://localhost:8000/ws"
CENTRAL, ADDED = 5000, 3000
TIMEOUT = 20  # seconds


def heavy_masses(frame: bytes) -> list[float]:
    mass = np.frombuffer(frame, np.float32).reshape(-1, 3)[:, 2]
    return mass[mass > 1000].tolist()


def main() -> int:
    with connect(URL) as ws:
        ws.send(json.dumps({"type": "add", "x": 30, "y": 0, "vx": 0, "vy": 0, "mass": ADDED}))
        started, seen_two, stars = time.monotonic(), False, []
        while time.monotonic() - started < TIMEOUT:
            stars = heavy_masses(ws.recv(timeout=5))
            seen_two = seen_two or len(stars) == 2
            if seen_two and len(stars) == 1:
                ok = CENTRAL + ADDED - 1 <= stars[0] < CENTRAL + ADDED + 50  # may swallow pebbles
                secs = time.monotonic() - started
                print(f"{'PASS' if ok else 'FAIL'}: one star of mass {stars[0]:.1f} after {secs:.1f}s")
                return 0 if ok else 1
    print(f"FAIL: no merge within {TIMEOUT}s (stars seen: {stars})")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, WebSocketException) as e:
        sys.exit(f"FAIL: could not talk to {URL}: {e!r}. Is the app running?")
