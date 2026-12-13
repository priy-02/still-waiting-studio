-- Portable analysis views for PostgreSQL and SQLite. All event times use UTC.
CREATE VIEW clean_events AS
SELECT DISTINCT source_id, ticket, team, event_time, kind FROM raw_events;

CREATE VIEW daily_movement AS
SELECT c.day, t.team,
 SUM(CASE WHEN e.kind='opened' THEN 1 ELSE 0 END) AS opened,
 SUM(CASE WHEN e.kind='reopened' THEN 1 ELSE 0 END) AS reopened,
 SUM(CASE WHEN e.kind='closed' THEN 1 ELSE 0 END) AS closed
FROM calendar c CROSS JOIN (SELECT DISTINCT team FROM clean_events) t
LEFT JOIN clean_events e ON substr(e.event_time,1,10)=c.day AND e.team=t.team
GROUP BY c.day,t.team;

CREATE VIEW backlog AS
SELECT *, SUM(opened+reopened-closed) OVER
 (PARTITION BY team ORDER BY day ROWS UNBOUNDED PRECEDING) AS open_at_end
FROM daily_movement;

CREATE VIEW ticket_summary AS
WITH ranked AS (
 SELECT *, ROW_NUMBER() OVER(PARTITION BY ticket ORDER BY event_time DESC,source_id DESC) AS pos
 FROM clean_events WHERE kind IN ('opened','closed','reopened')
), messages AS (
 SELECT ticket, MAX(CASE WHEN kind='customer message' THEN event_time END) AS last_customer,
 MAX(CASE WHEN kind='agent reply' THEN event_time END) AS last_reply
 FROM clean_events GROUP BY ticket
)
SELECT r.ticket,r.team,r.kind AS status,m.last_customer,m.last_reply
FROM ranked r JOIN messages m ON r.ticket=m.ticket WHERE r.pos=1;

CREATE VIEW follow_up AS
SELECT * FROM ticket_summary WHERE status<>'closed'
AND (last_reply IS NULL OR last_customer>last_reply);
