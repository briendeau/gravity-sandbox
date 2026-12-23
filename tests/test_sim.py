import numpy as np
from fastapi.testclient import TestClient

from server import app
from sim import Simulation


def bodies(*rows):
    """A simulation holding only the given (x, y, vx, vy, mass) rows."""
    s = Simulation(0)
    a = np.array(rows, dtype=float)
    s.pos, s.vel, s.mass = a[:, :2].copy(), a[:, 2:4].copy(), a[:, 4].copy()
    s.acc = s._accelerations()
    return s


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


def test_touching_bodies_merge():
    s = bodies((0, 0, 1, 0, 300), (3, 0, -1, 2, 100))
    s.step(1e-6)
    assert s.mass.tolist() == [400]
    assert np.allclose(s.pos, [[0.75, 0]], atol=1e-4)
    assert np.allclose(s.vel, [[0.5, 0.5]], atol=1e-4)
    assert s.acc.shape == (1, 2)


def test_chain_merges_but_distant_body_survives():
    # radius of mass 8 is 1.2, so neighbours 2 apart touch while the two ends do not
    s = bodies((0, 0, 0, 0, 8), (4, 0, 0, 0, 8), (2, 0, 0, 0, 8), (50, 0, 0, 0, 8))
    s.step(1e-6)
    assert s.mass.tolist() == [24, 8]


def test_near_miss_does_not_merge():
    s = bodies((0, 0, 0, 0, 8), (2.5, 0, 0, 0, 8))
    s.step(1e-6)
    assert len(s.mass) == 2


def test_merging_conserves_mass_and_momentum():
    s = Simulation(400, seed=1)
    mass, momentum = s.mass.sum(), (s.mass[:, None] * s.vel).sum(axis=0)
    for _ in range(300):
        s.step(0.02)
    assert len(s.mass) < 401  # otherwise this test proves nothing
    assert np.isclose(s.mass.sum(), mass)
    assert np.allclose((s.mass[:, None] * s.vel).sum(axis=0), momentum, atol=1e-6)


def test_websocket_streams_and_adds():
    with TestClient(app).websocket_connect("/ws") as ws:
        first = np.frombuffer(ws.receive_bytes(), np.float32).reshape(-1, 3)
        assert 300 < len(first) <= 401  # a few may already have merged
        assert not (first[:, 2] == 200).any()
        ws.send_text("not json")
        ws.send_json({"type": "add", "x": 500, "y": 0, "vx": 0, "vy": 0, "mass": 200})
        frames = (np.frombuffer(ws.receive_bytes(), np.float32).reshape(-1, 3) for _ in range(20))
        assert any((f[:, 2] == 200).any() for f in frames)
