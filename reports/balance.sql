-- Cross-check event balances against final ticket states
WITH totals AS (
  SELECT team, SUM(status <> 'closed') AS active FROM ticket_summary GROUP BY team
)
SELECT team, active, open_at_end, active - open_at_end AS mismatch
FROM backlog JOIN totals USING(team) WHERE day = (SELECT MAX(day) FROM calendar) ORDER BY team;
