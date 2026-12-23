---
name: check-app
description: Check that the gravity sandbox really works by running the tests, merging two stars in the live app, and looking at the page. Use after changing sim.py, server.py or static/index.html, or when asked to check, verify or smoke-test the app.
---

# Check the gravity sandbox

Run every step, even if an earlier one fails, then report. Do not fix anything unless asked.
Run commands from the repository root.

1. **Tests:** `.venv\Scripts\python -m pytest -q`
2. **Start the app:** use the `gravity` entry in `.claude/launch.json` (port 8000). If it is already
   running and a Python file has changed since it started, restart it: it does not reload by itself.
   Only stop a server that you started. If something else holds the port, ask first.
3. **Live merge:** `.venv\Scripts\python .claude\skills\check-app\scripts\check_merge.py`
   It drops a Star beside the central one over the websocket and waits for them to fuse.
4. **Look at the page:** open http://localhost:8000 in the browser and take a screenshot. Check that the
   star and its disc are drawn, the body count shows, and the console has no errors.
5. If the page changed, also use the control that changed.

## Report
One line per step with pass or fail and the evidence (test count, merged mass, what the page showed).
Say plainly if a step was skipped and why. Leave the app running so the user can try it.
