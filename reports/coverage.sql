-- Measure follow-up coverage including teams with no pending messages
SELECT t.team, COUNT(f.ticket) AS waiting, COUNT(p.ticket) AS planned,
       COUNT(f.ticket) - COUNT(p.ticket) AS unassigned
FROM (SELECT DISTINCT team FROM cases) t LEFT JOIN follow_up f USING(team)
LEFT JOIN plans p USING(ticket) GROUP BY t.team ORDER BY waiting DESC;
