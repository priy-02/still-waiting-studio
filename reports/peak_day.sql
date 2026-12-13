-- Identify peak backlog dates including ties
WITH peaks AS (
  SELECT *, RANK() OVER (PARTITION BY team ORDER BY open_at_end DESC) AS position FROM backlog
)
SELECT team, day, open_at_end FROM peaks WHERE position = 1 ORDER BY team, day;
