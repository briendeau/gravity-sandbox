"""FastAPI server: one independent simulation per browser tab."""
import asyncio
import math
from pathlib import Path

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from sim import Simulation

app = FastAPI()
INDEX = Path(__file__).parent / "static" / "index.html"
FPS = 30
DT = 0.02
SUBSTEPS = 2


@app.get("/")
def index() -> FileResponse:
    return FileResponse(INDEX)


def handle(sim: Simulation, state: dict, msg: dict) -> None:
    kind = msg.get("type")
    if kind == "add":
        x, y, vx, vy, mass = (float(msg[k]) for k in ("x", "y", "vx", "vy", "mass"))
        if all(math.isfinite(v) and abs(v) < 1e5 for v in (x, y, vx, vy)) and 0 < mass <= 10000:
            sim.add_body(x, y, vx, vy, mass)
    elif kind == "reset":
        sim.reset()
    elif kind == "pause":
        state["paused"] = not state["paused"]


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket) -> None:
    await ws.accept()
    sim = Simulation()
    state = {"paused": False}

    async def receive() -> None:
        while True:
            try:
                handle(sim, state, await ws.receive_json())
            except (KeyError, TypeError, ValueError, AttributeError):
                continue  # ignore malformed messages

    async def send() -> None:
        loop = asyncio.get_running_loop()
        while True:
            started = loop.time()
            if not state["paused"]:
                for _ in range(SUBSTEPS):
                    sim.step(DT)
            frame = np.column_stack((sim.pos, sim.mass)).astype(np.float32)
            await ws.send_bytes(frame.tobytes())
            # always yield a little so input is handled even when physics is slow
            await asyncio.sleep(max(0.005, 1 / FPS - (loop.time() - started)))

    tasks = [asyncio.create_task(receive()), asyncio.create_task(send())]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for t in pending:
        t.cancel()
    for t in done:
        exc = t.exception()
        if exc and not isinstance(exc, (WebSocketDisconnect, RuntimeError)):
            raise exc
