# Report catalog

Run `python report.py --help` from the project root. Use `python report.py movement > movement.csv` to save a spreadsheet-friendly export. The script initializes the database if needed, then enables read-only queries. Use SQLite 3.38 or newer for the age report.

| Report | Question |
| --- | --- |
| [import_quality](import_quality.sql) | Count repeated imports by team |
| [weekly_change](weekly_change.sql) | Compare team backlog at consecutive Sunday cutoffs |
| [peak_day](peak_day.sql) | Identify peak backlog dates including ties |
| [movement](movement.sql) | Reconcile last week’s inflow and closures |
| [repeat_cases](repeat_cases.sql) | Find cases with multiple reopenings |
| [oldest](oldest.sql) | Rank unanswered tickets within each team |
| [age_bands](age_bands.sql) | Group unanswered messages by elapsed waiting time |
| [coverage](coverage.sql) | Measure follow-up coverage including teams with no pending messages |
| [workload](workload.sql) | Count assignments by owner and team |
| [handoffs](handoffs.sql) | Trace ownership changes across plan revisions |
| [integrity](integrity.sql) | Flag discrepancies between plan history and current revisions |
| [balance](balance.sql) | Cross-check event balances against final ticket states |

An empty handoffs or workload report is expected until you assign tickets and change owners. The repeat_cases report counts multiple reopenings on a single ticket and is empty on this seed. The integrity report should remain empty. Check that every mismatch in balance is zero.
