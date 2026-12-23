# Gravity Sandbox

N-body gravity simulated in Python (NumPy), streamed by FastAPI over a websocket and drawn on a browser canvas.

## Commands
Use the project's virtual environment (Windows paths shown):

- Install: `.venv\Scripts\python -m pip install -r requirements-dev.txt`
- Run: `.venv\Scripts\python -m uvicorn server:app --reload`, then open http://127.0.0.1:8000
- Test: `.venv\Scripts\python -m pytest`

## Layout
- `sim.py`: all physics. No web code here.
- `server.py`: one independent `Simulation` per websocket connection; validates client messages.
- `static/index.html`: the whole front end, plain JavaScript with no build step.
- `tests/test_sim.py`: physics and websocket tests.

## Things to know
- Each frame is a flat float32 array of `x, y, mass` per body. Changing it means updating `server.py`, `index.html` and the tests together.
- `radius()` exists in both `sim.py` and `index.html`. Keep them identical, so bodies merge at the size they are drawn.
- `_merge_touching()` reuses the distances saved by `_accelerations()`, so call it only while positions are unchanged since then.
- Merging must conserve total mass and momentum. It does lose energy, which is expected.
- Bodies can merge at any step, so never rely on an exact body count or a fixed index in a running simulation.
- Physics is O(n²) per step, with 2 steps per frame. Near `MAX_BODIES` (1000) it already misses 30 FPS, so measure step time when changing `sim.py`.

## Before finishing a change
- Run the tests, and add one for new physics behaviour.
- For visible changes, check the running app in a browser.
