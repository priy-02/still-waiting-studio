-- Rank unanswered tickets within each team
SELECT team, ticket, last_customer,
       ROW_NUMBER() OVER (PARTITION BY team ORDER BY last_customer, ticket) AS priority
FROM follow_up ORDER BY team, priority;
