-- Flag discrepancies between plan history and current revisions
SELECT p.ticket, p.revision, COUNT(h.revision) AS entries
FROM plans p LEFT JOIN plan_history h USING(ticket)
GROUP BY p.ticket HAVING COUNT(h.revision) <> p.revision OR MAX(h.revision) <> p.revision;
