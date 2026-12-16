WITH
weighted AS (
    SELECT COALESCE(NULLIF(team, ''), 'Unallocated') AS team,
           SUM(usage_units) AS units
    FROM billing WHERE kind = 'usage' GROUP BY 1
),
pool AS (SELECT amount_cents AS cents FROM billing WHERE kind = 'shared'),
shares AS (
    SELECT team, units, cents,
           cents * units / SUM(units) OVER () AS floor_cents,
           cents * units % SUM(units) OVER () AS remainder
    FROM weighted CROSS JOIN pool
),
rounded AS (
    SELECT team, units,
           floor_cents + CASE
               WHEN ROW_NUMBER() OVER (ORDER BY remainder DESC, team COLLATE BINARY)
                    <= cents - SUM(floor_cents) OVER ()
               THEN 1 ELSE 0 END AS shared_cents
    FROM shares
),
direct AS (
    SELECT COALESCE(NULLIF(team, ''), 'Unallocated') AS team,
           SUM(amount_cents) AS direct_cents
    FROM billing WHERE kind = 'direct' GROUP BY 1
),
owners AS (SELECT team FROM weighted UNION SELECT team FROM direct)
SELECT owners.team,
       COALESCE(rounded.units, 0),
       COALESCE(direct.direct_cents, 0),
       COALESCE(rounded.shared_cents, 0)
FROM owners LEFT JOIN direct USING (team) LEFT JOIN rounded USING (team)
ORDER BY owners.team = 'Unallocated', owners.team COLLATE BINARY;
