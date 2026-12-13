-- Compare team backlog at consecutive Sunday cutoffs
SELECT team, day, open_at_end,
       open_at_end - LAG(open_at_end) OVER (PARTITION BY team ORDER BY day) AS weekly_change
FROM backlog WHERE strftime('%w', day) = '0' ORDER BY day, team;
