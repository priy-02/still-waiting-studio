-- Group unanswered messages by elapsed waiting time
WITH ages AS (
  SELECT team, (unixepoch(MAX(day) || ' 23:59:59') - unixepoch(last_customer))/3600 AS hours
  FROM follow_up CROSS JOIN calendar GROUP BY team, ticket
)
SELECT team, SUM(hours < 24) AS under_24h, SUM(hours BETWEEN 24 AND 47) AS from_24h,
       SUM(hours >= 48) AS at_least_48h FROM ages GROUP BY team;
