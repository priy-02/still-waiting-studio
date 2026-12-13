# Data dictionary

The 56 calendar dates span 5 October through 29 November 2026. The fixed snapshot ends at 23:59:59 UTC. Names and subjects are synthetic display labels computed from ticket IDs.

| Field | Meaning |
| --- | --- |
| source_id | Source event identifier and tie breaker for equal timestamps |
| ticket | Stable numeric case identifier |
| team | One fixed support team per case |
| event_time | UTC timestamp recorded to the second |
| kind | opened, reopened, closed, customer message or agent reply |

The import contains 1,984 rows. Removing 65 exact duplicates leaves 1,919 events across 420 tickets. A calendar cross join keeps inactive dates visible. A running sum of openings plus reopenings minus closures produces each end-of-day backlog.

The latest lifecycle event determines open status. The queue contains open tickets with an unanswered customer message. The sample assumes every case has a customer message. For a new dataset, validate that assumption and handle transfers, missing messages and conflicting source IDs before interpreting results.

Plans are a separate record of analyst work. Their timestamps reflect actual save time. Editing a plan leaves the historical support events unchanged.
