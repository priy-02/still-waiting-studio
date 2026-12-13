# Still Waiting Studio

[Open the live demo](https://still-waiting-studio.edgywaterbuck64.chatgpt.site) · [Read the investigation](docs/investigation.md) · [Explore 12 SQL reports](reports/README.md)

**Why did the support backlog double in one week, and who needs a reply first?** Still Waiting Studio turns a stream of support events into an eight-week dashboard and a prioritized follow-up queue. Select a team, inspect a customer's timeline, assign the next action and review the history of changes.

## What the data shows

| Metric | Result |
| --- | ---: |
| Fictional tickets | 420 |
| Events after removing duplicate imports | 1,919 |
| Open tickets on 22 November 2026 | 12 |
| Open tickets on 29 November 2026 | 24 |
| Customers waiting for a reply | 17 |
| Waiting customers in Billing | 15 |

Billing went from 6 open tickets to 19. Technical support reduced its backlog by one while Account access stayed flat. The [weekly reconciliation](docs/investigation.md) shows how 49 new tickets, 16 reopenings and 53 closures produced the change.

## Try it in a minute

1. Choose **Billing** and change **Trend period** to **7 days**. Expand **View daily counts** to see how the queue changed.
2. Search for **1119** in the follow-up queue. Inspect the last customer message and the 59-hour wait.
3. Assign Maya Shah, enter “Check the cancellation date and refund status” and save.
4. Filter by **Planned** and reload. Open the ticket again to review revision 1.

The public demo uses synthetic data and saves edits in your browser only. Run the full Python app below to use the REST API and SQLite database. Neither edition sends customer messages.

## Skills demonstrated

| Area | Technologies and implementation |
| --- | --- |
| Backend engineering | Python, FastAPI, Uvicorn, Pydantic validation, REST endpoints and HTTP error handling |
| Data engineering | CSV ingestion, SQLite views, deduplication, CTEs, joins and window functions |
| Analytics | Backlog reconciliation, ranking, waiting-time analysis and team-level attribution |
| Frontend | JavaScript, Fetch API, semantic HTML, responsive CSS, SVG charts and reduced-motion support |
| Reliability | SQLite transactions, optimistic concurrency, revision history and rollback tests |
| Delivery | Git, Docker Compose configuration, a Windows launcher and a reproducible static demo export |

## Run locally

Install Python 3.11 or newer. Clone this repository or download and extract the ZIP. On Windows, double-click **start-windows.cmd** in the project folder. The first launch needs internet access to install dependencies. Keep the terminal open and press Ctrl+C to stop.

### Windows PowerShell in VS Code

```powershell
git clone https://github.com/priy-02/still-waiting-studio.git
cd still-waiting-studio
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

If you extracted the ZIP, open that folder in VS Code and start at the third command.

### macOS or Linux

```sh
git clone https://github.com/priy-02/still-waiting-studio.git
cd still-waiting-studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Open [the dashboard](http://127.0.0.1:8127) or [interactive API docs](http://127.0.0.1:8127/docs). The app creates `runtime/studio.sqlite3` on first launch. No separate database server or Node.js installation is required.

## How a save works

The JavaScript client loads daily counts and the queue from `GET /api/workspace`. Opening a ticket calls `GET /api/tickets/{ticket}`. The form sends an owner, note and expected revision to `PUT /api/tickets/{ticket}/plan`. FastAPI checks the fields and writes the plan and its history together. If two tabs edit the same revision, the second save returns HTTP 409 so the user can review the newer entry.

## Tests and reports

Run from the project root with the virtual environment activated. In Windows PowerShell you can substitute `.\.venv\Scripts\python.exe` for `python`.

```sh
python -m unittest discover -s tests -v
python report.py movement
python report.py balance
python report.py coverage > coverage.csv
```

Tests use temporary databases and cover the analytical results, input boundaries, simultaneous updates, rollback, persistence after a restart and isolation of demo data.

## Project guide

- [Data dictionary](docs/data.md) explains the event fields and snapshot assumptions.
- [API walkthrough](docs/api.md) includes PowerShell requests and conflict recovery.
- [Deployment guide](docs/deployment.md) covers Docker, local storage and rebuilding the demo.
- [SQL views](sql/analysis.sql) reconstruct the backlog from [seed data](seed/).
- [FastAPI service](app.py) serves the [dashboard](web/) and handles plan revisions.

This is a single-user portfolio application built with fictional records. Keep the writable API on a trusted machine and use fictional notes for demonstrations.
