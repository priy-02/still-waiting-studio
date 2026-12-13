# Try a follow-up against the local API

Start the server and visit [interactive API docs](http://127.0.0.1:8127/docs). In a second PowerShell terminal, run the following against a fresh database.

```powershell
$api = 'http://127.0.0.1:8127/api'
(Invoke-RestMethod "$api/workspace").queue | Select-Object -First 3
$ticket = Invoke-RestMethod "$api/tickets/1119"
$ticket.events
$body = @{ owner='Maya Shah'; note='Check refund status'; revision=0 } | ConvertTo-Json
Invoke-RestMethod "$api/tickets/1119/plan" -Method Put -Body $body -ContentType 'application/json'
```

The first save returns revision 1. Repeating the same write returns HTTP 409. Fetch the ticket again, review its current plan, then use its revision for your next edit. The history lists the newest save first.

HTTP 422 indicates invalid fields. Use an owner returned in the workspace, a trimmed note of 3–500 characters and a nonnegative revision. HTTP 404 means the ticket is missing or ineligible for that action. A closed ticket can be inspected but cannot receive a new plan.
