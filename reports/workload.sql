-- Count assignments by owner and team
SELECT owner, team, COUNT(*) AS assignments, MAX(saved_at) AS last_change
FROM plans JOIN cases USING(ticket) GROUP BY owner, team ORDER BY assignments DESC, owner, team;
