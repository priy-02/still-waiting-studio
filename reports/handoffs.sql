-- Trace ownership changes across plan revisions
WITH changes AS (
  SELECT ticket, revision, saved_at, owner,
         LAG(owner) OVER (PARTITION BY ticket ORDER BY revision) AS previous_owner
  FROM plan_history
)
SELECT * FROM changes WHERE owner <> previous_owner ORDER BY saved_at DESC, ticket;
