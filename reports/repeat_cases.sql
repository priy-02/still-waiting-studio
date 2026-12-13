-- Find cases with multiple reopenings
SELECT team, ticket, COUNT(*) AS reopenings, MAX(event_time) AS latest
FROM clean_events WHERE kind = 'reopened'
GROUP BY team, ticket HAVING COUNT(*) > 1 ORDER BY reopenings DESC, ticket;
