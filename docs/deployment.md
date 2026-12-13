# Running each edition

## Full application

Run `python run.py` after installing the dependencies or use `docker compose up --build` from the project root with Docker installed. Visit http://127.0.0.1:8127. Stop the container with `docker compose down`. The named plans volume survives a normal shutdown.

The Python server defaults to runtime/studio.sqlite3. Set STILL_WAITING_DB before starting to use a separate database. Stop the app before copying that file for backup. Keep this single-user API on a trusted machine. Add authentication, authorization and a backup policy before sharing a writable service.

## Hosted demonstration

Run these commands in the Python environment from the README.

```sh
python build_demo.py
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8080. The exporter starts with an empty temporary database and packages the dashboard, a JSON snapshot and the browser storage adapter. Serve dist at the origin root. The live demo is a separate release. Updates to GitHub do not automatically redeploy it.

Each browser profile stores its own edits. Clearing site data removes those edits. Only use fictional notes. The live site has no shared API or cross-device synchronization.
