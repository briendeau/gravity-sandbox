import numpy as np
from fastapi.testclient import TestClient

from server import app
from sim import Simulation


def test_momentum_conserved():
    s = Simulation(100, seed=1)
    before = (s.mass[:, None] * s.vel).sum(axis=0)
    for _ in range(200):
        s.step(0.02)
    assert np.allclose(before, (s.mass[:, None] * s.vel).sum(axis=0), atol=1e-6)


def test_energy_roughly_stable():
    s = Simulation(100, seed=1)
    e0 = s.energy()
    for _ in range(500):
        s.step(0.02)
    assert abs((s.energy() - e0) / e0) < 0.02


def test_websocket_streams_and_adds():
    with TestClient(app).websocket_connect("/ws") as ws:
        assert len(ws.receive_bytes()) == 401 * 12
        ws.send_text("not json")
        ws.send_json({"type": "add", "x": 500, "y": 0, "vx": 0, "vy": 0, "mass": 200})
        assert any(len(ws.receive_bytes()) == 402 * 12 for _ in range(20))
