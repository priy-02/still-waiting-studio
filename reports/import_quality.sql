-- Count repeated imports by team
WITH raw AS (SELECT team, COUNT(*) AS received FROM raw_events GROUP BY team)
SELECT team, received, COUNT(*) AS unique_events, received - COUNT(*) AS duplicates
FROM raw JOIN clean_events USING(team) GROUP BY team, received ORDER BY duplicates DESC;
