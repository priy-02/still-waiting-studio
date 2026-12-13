-- Reconcile last week’s inflow and closures
SELECT team, SUM(opened) AS new_tickets, SUM(reopened) AS reopenings,
       SUM(closed) AS closures, SUM(opened + reopened - closed) AS net_change
FROM backlog WHERE day > date((SELECT MAX(day) FROM calendar), '-7 days')
GROUP BY team ORDER BY net_change DESC;
