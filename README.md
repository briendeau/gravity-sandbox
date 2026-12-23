# Gravity Sandbox

N-body gravity in Python (NumPy + FastAPI), drawn in the browser over a websocket.

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn server:app --reload

Open http://127.0.0.1:8000. Drag to fling a new body. Bodies that touch merge into one.

## Test
    pip install -r requirements-dev.txt
    python -m pytest

## Ideas to try next
- Barnes-Hut to get past a few thousand bodies
- Zoom and pan
