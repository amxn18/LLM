# Text-to-SQL Evaluation Report

- **Started:** 2026-11-27 19:21:46 India Standard Time
- **Database:** `ipl_db.sqlite3`
- **Golden dataset:** `golden_hard.csv`
- **Candidate models:** 5

---

# Evaluation Configuration
- **Database:** `ipl_db.sqlite3`
- **Golden dataset:** `golden_hard.csv`
- **Golden questions:** 20
- **Candidate models:** 5

---

# Model Evaluation

===========================================================================
MODEL: GPT-OSS-20B
PROVIDER: GROQ
MODEL ID: openai/gpt-oss-20b
===========================================================================

## Model: GPT-OSS-20B
- **Provider:** GROQ
- **Model ID:** `openai/gpt-oss-20b`

| Question | Difficulty | Verdict | Generation | Execution |
|---:|---|---|---:|---:|
| 1 | hard | **PASS** | 1.99s | 0.1620s |

### Question 1 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.99s
- **Execution latency:** 0.1620s

**Generated SQL:**
```sql
SELECT SUM(match_runs) * 1.0 / (SELECT COUNT(*) FROM matches) AS avg_runs_per_match
FROM (
  SELECT match_id, SUM(CAST(total_runs AS INTEGER)) AS match_runs
  FROM deliveries
  GROUP BY match_id
);
```

---
| 2 | hard | **PASS** | 1.04s | 0.5607s |

### Question 2 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.04s
- **Execution latency:** 0.5607s

**Generated SQL:**
```sql
SELECT batter,
       100.0 * SUM(CASE WHEN CAST(batsman_runs AS INTEGER) IN (4,6) THEN CAST(batsman_runs AS INTEGER) ELSE 0 END) /
       SUM(CAST(batsman_runs AS INTEGER)) AS boundary_percentage
FROM deliveries
GROUP BY batter
HAVING SUM(CAST(batsman_runs AS INTEGER)) >= 500
ORDER BY boundary_percentage DESC
LIMIT 1;
```

---
| 3 | hard | **FAIL** | 0.70s | 0.3987s |

### Question 3 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.70s
- **Execution latency:** 0.3987s

**Generated SQL:**
```sql
SELECT COUNT(*) AS num_players
FROM (
    SELECT batter, SUM(CAST(batsman_runs AS INTEGER)) AS total_runs
    FROM deliveries
    GROUP BY batter
    HAVING total_runs >= 1000
);
```

---
| 4 | hard | **FAIL** | 0.93s | 0.2222s |

### Question 4 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.93s
- **Execution latency:** 0.2222s

**Generated SQL:**
```sql
SELECT bowler, COUNT(*) AS legal_deliveries
FROM deliveries
WHERE extras_type IS NULL OR extras_type NOT IN ('wide', 'no-ball')
GROUP BY bowler
ORDER BY legal_deliveries DESC
LIMIT 1;
```

---
| 5 | hard | **PASS** | 0.74s | 0.8276s |

### Question 5 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.74s
- **Execution latency:** 0.8276s

**Generated SQL:**
```sql
SELECT batter, SUM(CAST(batsman_runs AS INTEGER)) AS runs
FROM deliveries
GROUP BY match_id, batter
ORDER BY runs DESC
LIMIT 1;
```

---
| 6 | hard | **PASS** | 0.74s | 0.0021s |

### Question 6 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.74s
- **Execution latency:** 0.0021s

**Generated SQL:**
```sql
SELECT winner AS team, COUNT(*) AS wins
FROM matches
WHERE winner = team2
GROUP BY winner
ORDER BY wins DESC
LIMIT 1;
```

---
| 7 | hard | **FAIL** | 0.73s | 0.1547s |

### Question 7 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.73s
- **Execution latency:** 0.1547s

**Generated SQL:**
```sql
SELECT SUM(CAST(total_runs AS INTEGER)) AS total_powerplay_runs
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 0 AND 5;
```

---
| 8 | hard | **PASS** | 1.17s | 0.5773s |

### Question 8 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.17s
- **Execution latency:** 0.5773s

**Generated SQL:**
```sql
SELECT batter, SUM(CAST(batsman_runs AS INTEGER)) AS total_runs
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 15 AND 19
GROUP BY batter
ORDER BY total_runs DESC
LIMIT 1;
```

---
| 9 | brutal | **FAIL** | 1.20s | 0.4932s |

### Question 9 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.20s
- **Execution latency:** 0.4932s

**Generated SQL:**
```sql
SELECT
    batter,
    SUM(CAST(batsman_runs AS INTEGER)) * 100.0 /
    COUNT(CASE WHEN extras_type NOT IN ('wide', 'no ball') THEN 1 END) AS strike_rate
FROM deliveries
GROUP BY batter
HAVING SUM(CAST(batsman_runs AS INTEGER)) >= 300
ORDER BY strike_rate DESC
LIMIT 1;
```

---
| 10 | brutal | **FAIL** | 1.57s | 0.7983s |

### Question 10 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.57s
- **Execution latency:** 0.7983s

**Generated SQL:**
```sql
SELECT bowler,
       SUM(CAST(total_runs AS INTEGER)) / (SUM(CASE WHEN extras_type NOT IN ('wides','no balls') THEN 1 ELSE 0 END)/6.0) AS economy
FROM deliveries
GROUP BY bowler
HAVING SUM(CASE WHEN extras_type NOT IN ('wides','no balls') THEN 1 ELSE 0 END) >= 1000
ORDER BY economy ASC
LIMIT 1;
```

---
| 11 | brutal | **FAIL** | 1.57s | 0.0891s |

### Question 11 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.57s
- **Execution latency:** 0.0891s

**Generated SQL:**
```sql
WITH bowler_stats AS (
  SELECT
    bowler,
    SUM(CAST(total_runs AS INTEGER)) AS runs_conceded,
    COUNT(*) AS wickets
  FROM deliveries
  WHERE is_wicket = '1'
    AND dismissal_kind NOT IN ('run out','retired hurt','retired out','obstructing the field')
  GROUP BY bowler
  HAVING COUNT(*) >= 30
)
SELECT bowler, CAST(runs_conceded AS REAL)/wickets AS average
FROM bowler_stats
ORDER BY average ASC
LIMIT 1;
```

---
| 12 | brutal | **PASS** | 1.07s | 0.5415s |

### Question 12 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.07s
- **Execution latency:** 0.5415s

**Generated SQL:**
```sql
SELECT season, batting_team, total_runs
FROM (
    SELECT m.season,
           d.batting_team,
           SUM(CAST(d.total_runs AS INTEGER)) AS total_runs,
           RANK() OVER (PARTITION BY m.season ORDER BY SUM(CAST(d.total_runs AS INTEGER)) DESC) AS rnk
    FROM deliveries d
    JOIN matches m ON d.match_id = m.id
    GROUP BY m.season, d.batting_team
) t
WHERE rnk = 1
ORDER BY season;
```

---
| 13 | brutal | **PASS** | 0.83s | 0.2724s |

### Question 13 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.83s
- **Execution latency:** 0.2724s

**Generated SQL:**
```sql
SELECT batter,
       ROUND(SUM(CAST(batsman_runs AS INTEGER)) * 1.0 / COUNT(DISTINCT match_id), 2) AS avg_runs_per_match
FROM deliveries
GROUP BY batter
HAVING COUNT(DISTINCT match_id) >= 30
ORDER BY avg_runs_per_match DESC
LIMIT 1;
```

---
| 14 | brutal | **PASS** | 5.29s | 0.1999s |

### Question 14 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 5.29s
- **Execution latency:** 0.1999s

**Generated SQL:**
```sql
SELECT m.winner, d.second_innings_runs
FROM (
    SELECT match_id, batting_team, SUM(CAST(total_runs AS INTEGER)) AS second_innings_runs
    FROM deliveries
    WHERE inning = '2'
    GROUP BY match_id, batting_team
) d
JOIN matches m ON m.id = d.match_id
WHERE m.winner = d.batting_team
ORDER BY d.second_innings_runs DESC
LIMIT 1;
```

---
| 15 | brutal | **PASS** | 5.21s | 0.0587s |

### Question 15 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 5.21s
- **Execution latency:** 0.0587s

**Generated SQL:**
```sql
SELECT bowler, COUNT(*) AS wicket_count
FROM deliveries
WHERE is_wicket = '1'
  AND dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field')
  AND CAST(over AS INTEGER) BETWEEN 15 AND 19
GROUP BY bowler
ORDER BY wicket_count DESC
LIMIT 1;
```

---
| 16 | brutal | **FAIL** | 4.73s | 0.2839s |

### Question 16 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 4.73s
- **Execution latency:** 0.2839s

**Generated SQL:**
```sql
SELECT
    batter,
    COUNT(*) AS balls_faced
FROM
    deliveries
WHERE
    batter IS NOT NULL
GROUP BY
    batter
HAVING
    SUM(CASE WHEN player_dismissed = batter THEN 1 ELSE 0 END) = 0
ORDER BY
    balls_faced DESC
LIMIT 1;
```

---
| 17 | brutal | **FAIL** | 3.00s | 0.0097s |

### Question 17 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 3.00s
- **Execution latency:** 0.0097s

**Generated SQL:**
```sql
SELECT ROUND(100.0 * SUM(CASE WHEN toss_decision = 'field' AND toss_winner = winner THEN 1 ELSE 0 END) / COUNT(*), 2) AS percentage FROM matches;
```

---
| 18 | brutal | **FAIL** | 6.58s | 0.0027s |

### Question 18 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 6.58s
- **Execution latency:** 0.0027s

**Generated SQL:**
```sql
WITH matches_2023 AS (
  SELECT * FROM matches WHERE season = '2023'
),
team_matches AS (
  SELECT team, COUNT(*) AS total_matches
  FROM (
    SELECT team1 AS team FROM matches_2023
    UNION ALL
    SELECT team2 AS team FROM matches_2023
  ) t
  GROUP BY team
),
team_wins AS (
  SELECT winner AS team, COUNT(*) AS wins
  FROM matches_2023
  GROUP BY winner
)
SELECT tm.team,
       ROUND(CAST(COALESCE(tw.wins,0) AS REAL) * 100.0 / tm.total_matches, 2) AS win_percentage
FROM team_matches tm
LEFT JOIN team_wins tw ON tm.team = tw.team
WHERE tm.total_matches >= 5
ORDER BY win_percentage DESC
LIMIT 1;
```

---
| 19 | brutal | **PASS** | 9.07s | 0.0720s |

### Question 19 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 9.07s
- **Execution latency:** 0.0720s

**Generated SQL:**
```sql
SELECT bowler, player_dismissed, COUNT(*) AS dismissal_count
FROM deliveries
WHERE is_wicket = '1' AND dismissal_kind <> 'run out'
GROUP BY bowler, player_dismissed
ORDER BY dismissal_count DESC
LIMIT 1;
```

---
| 20 | brutal | **FAIL** | 5.21s | 0.0597s |

### Question 20 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 5.21s
- **Execution latency:** 0.0597s

**Generated SQL:**
```sql
WITH first_innings AS (
  SELECT
    match_id,
    SUM(CAST(total_runs AS INTEGER)) AS first_total,
    MAX(batting_team) AS batting_team_first
  FROM deliveries
  WHERE inning = '1'
  GROUP BY match_id
)
SELECT AVG(first_total) AS avg_first_innings_total
FROM first_innings fi
JOIN matches m ON fi.match_id = m.id
WHERE m.winner <> fi.batting_team_first;
```

---

### Model Summary
- **Correct:** 10/20
- **Execution accuracy:** 50.00%

---

===========================================================================
MODEL: GPT-OSS-120B
PROVIDER: GROQ
MODEL ID: openai/gpt-oss-120b
===========================================================================

## Model: GPT-OSS-120B
- **Provider:** GROQ
- **Model ID:** `openai/gpt-oss-120b`

| Question | Difficulty | Verdict | Generation | Execution |
|---:|---|---|---:|---:|
| 1 | hard | **PASS** | 0.83s | 0.0447s |

### Question 1 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.83s
- **Execution latency:** 0.0447s

**Generated SQL:**
```sql
SELECT 
    (SELECT COALESCE(SUM(CAST(total_runs AS INTEGER)), 0) FROM deliveries) * 1.0 /
    (SELECT COUNT(*) FROM matches) AS avg_runs_per_match;
```

---
| 2 | hard | **FAIL** | 1.33s | 0.1103s |

### Question 2 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.33s
- **Execution latency:** 0.1103s

**Generated SQL:**
```sql
SELECT batter,
       ROUND(100.0 * boundary_runs / total_runs, 2) AS boundary_percentage
FROM (
    SELECT batter,
           SUM(CAST(batsman_runs AS INTEGER)) AS total_runs,
           SUM(CASE WHEN batsman_runs IN ('4','6') THEN CAST(batsman_runs AS INTEGER) ELSE 0 END) AS boundary_runs
    FROM deliveries
    GROUP BY batter
    HAVING total_runs >= 500
) 
ORDER BY boundary_percentage DESC
LIMIT 1;
```

---
| 3 | hard | **PASS** | 0.91s | 0.0708s |

### Question 3 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.91s
- **Execution latency:** 0.0708s

**Generated SQL:**
```sql
SELECT COUNT(*) 
FROM (
    SELECT batter
    FROM deliveries
    GROUP BY batter
    HAVING SUM(CAST(batsman_runs AS INTEGER)) >= 1000
);
```

---
| 4 | hard | **FAIL** | 1.71s | 0.1008s |

### Question 4 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.71s
- **Execution latency:** 0.1008s

**Generated SQL:**
```sql
SELECT bowler, COUNT(*) AS ball_count
FROM deliveries
WHERE extras_type IS NULL OR extras_type NOT IN ('wide', 'no ball', 'no_ball', 'wides', 'no-balls')
GROUP BY bowler
ORDER BY ball_count DESC
LIMIT 1;
```

---
| 5 | hard | **PASS** | 1.07s | 0.1430s |

### Question 5 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.07s
- **Execution latency:** 0.1430s

**Generated SQL:**
```sql
SELECT batter, total_runs
FROM (
    SELECT batter, match_id, SUM(CAST(batsman_runs AS INTEGER)) AS total_runs
    FROM deliveries
    GROUP BY match_id, batter
) 
ORDER BY total_runs DESC
LIMIT 1
```

---
| 6 | hard | **PASS** | 1.16s | 0.0753s |

### Question 6 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.16s
- **Execution latency:** 0.0753s

**Generated SQL:**
```sql
SELECT d2.batting_team AS team, COUNT(*) AS wins
FROM (
    SELECT match_id, batting_team
    FROM deliveries
    WHERE inning = '2'
    GROUP BY match_id
) d2
JOIN matches m ON m.id = d2.match_id
WHERE m.winner = d2.batting_team
GROUP BY d2.batting_team
ORDER BY wins DESC
LIMIT 1;
```

---
| 7 | hard | **FAIL** | 0.79s | 0.0660s |

### Question 7 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.79s
- **Execution latency:** 0.0660s

**Generated SQL:**
```sql
SELECT SUM(CAST(total_runs AS INTEGER)) AS powerplay_runs
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 0 AND 5;
```

---
| 8 | hard | **PASS** | 0.86s | 0.0359s |

### Question 8 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.86s
- **Execution latency:** 0.0359s

**Generated SQL:**
```sql
SELECT batter, SUM(CAST(batsman_runs AS INTEGER)) AS runs
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 15 AND 19
GROUP BY batter
ORDER BY runs DESC
LIMIT 1;
```

---
| 9 | brutal | **FAIL** | 1.21s | 0.0905s |

### Question 9 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.21s
- **Execution latency:** 0.0905s

**Generated SQL:**
```sql
SELECT batter,
       (SUM(CAST(batsman_runs AS INTEGER)) * 100.0) / NULLIF(SUM(CASE WHEN extras_type = 'wide' THEN 0 ELSE 1 END), 0) AS strike_rate
FROM deliveries
GROUP BY batter
HAVING SUM(CAST(batsman_runs AS INTEGER)) >= 300
ORDER BY strike_rate DESC
LIMIT 1;
```

---
| 10 | brutal | **FAIL** | 1.65s | 0.1204s |

### Question 10 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.65s
- **Execution latency:** 0.1204s

**Generated SQL:**
```sql
SELECT
    bowler,
    (SUM(CAST(total_runs AS INTEGER)) * 6.0) / SUM(
        CASE
            WHEN extras_type IS NULL
                 OR LOWER(extras_type) NOT IN ('wide', 'no ball', 'wides', 'no-balls')
            THEN 1
            ELSE 0
        END
    ) AS economy
FROM deliveries
GROUP BY bowler
HAVING SUM(
        CASE
            WHEN extras_type IS NULL
                 OR LOWER(extras_type) NOT IN ('wide', 'no ball', 'wides', 'no-balls')
            THEN 1
            ELSE 0
        END
    ) >= 1000
ORDER BY economy ASC
LIMIT 1;
```

---
| 11 | brutal | **FAIL** | 1.50s | 0.1010s |

### Question 11 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 1.50s
- **Execution latency:** 0.1010s

**Generated SQL:**
```sql
WITH bowler_stats AS (
    SELECT
        bowler,
        SUM(CAST(total_runs AS INTEGER)) AS runs_conceded,
        SUM(CASE
                WHEN is_wicket = '1' AND dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field')
                THEN 1 ELSE 0 END) AS wickets
    FROM deliveries
    GROUP BY bowler
    HAVING wickets >= 30
)
SELECT
    bowler,
    ROUND(runs_conceded * 1.0 / wickets, 3) AS average
FROM bowler_stats
ORDER BY average ASC
LIMIT 1;
```

---
| 12 | brutal | **PASS** | 1.27s | 0.1592s |

### Question 12 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 1.27s
- **Execution latency:** 0.1592s

**Generated SQL:**
```sql
WITH team_runs AS (
  SELECT m.season,
         d.batting_team AS team,
         SUM(CAST(d.total_runs AS INTEGER)) AS runs
  FROM deliveries d
  JOIN matches m ON d.match_id = m.id
  GROUP BY m.season, d.batting_team
),
ranked AS (
  SELECT season,
         team,
         runs,
         ROW_NUMBER() OVER (PARTITION BY season ORDER BY runs DESC) AS rn
  FROM team_runs
)
SELECT season, team, runs
FROM ranked
WHERE rn = 1
ORDER BY season;
```

---
| 13 | brutal | **PASS** | 0.81s | 0.1054s |

### Question 13 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.81s
- **Execution latency:** 0.1054s

**Generated SQL:**
```sql
SELECT batter,
       SUM(CAST(batsman_runs AS INTEGER)) * 1.0 / COUNT(DISTINCT match_id) AS avg_runs_per_match
FROM deliveries
GROUP BY batter
HAVING COUNT(DISTINCT match_id) >= 30
ORDER BY avg_runs_per_match DESC
LIMIT 1;
```

---
| 14 | brutal | **PASS** | 2.99s | 0.0922s |

### Question 14 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 2.99s
- **Execution latency:** 0.0922s

**Generated SQL:**
```sql
SELECT m.winner AS winning_team, s.second_innings_total AS runs
FROM (
    SELECT match_id, SUM(CAST(total_runs AS INTEGER)) AS second_innings_total
    FROM deliveries
    WHERE inning = '2'
    GROUP BY match_id
) s
JOIN matches m ON m.id = s.match_id
WHERE m.winner = CASE
    WHEN m.toss_decision = 'field' THEN m.toss_winner
    ELSE CASE
        WHEN m.toss_winner = m.team1 THEN m.team2
        ELSE m.team1
    END
END
ORDER BY s.second_innings_total DESC
LIMIT 1;
```

---
| 15 | brutal | **PASS** | 8.50s | 0.0838s |

### Question 15 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 8.50s
- **Execution latency:** 0.0838s

**Generated SQL:**
```sql
SELECT bowler, COUNT(*) AS wickets
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 15 AND 19
  AND is_wicket = '1'
  AND dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field')
GROUP BY bowler
ORDER BY wickets DESC
LIMIT 1;
```

---
| 16 | brutal | **PASS** | 4.01s | 0.1381s |

### Question 16 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 4.01s
- **Execution latency:** 0.1381s

**Generated SQL:**
```sql
SELECT d.batter AS batter, COUNT(*) AS balls_faced
FROM deliveries d
WHERE d.batter IS NOT NULL AND d.batter <> ''
  AND d.batter NOT IN (
    SELECT DISTINCT player_dismissed
    FROM deliveries
    WHERE player_dismissed IS NOT NULL AND player_dismissed <> ''
  )
GROUP BY d.batter
ORDER BY balls_faced DESC
LIMIT 1;
```

---
| 17 | brutal | **PASS** | 2.95s | 0.0014s |

### Question 17 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 2.95s
- **Execution latency:** 0.0014s

**Generated SQL:**
```sql
SELECT (100.0 * SUM(CASE WHEN toss_winner = winner AND toss_decision = 'field' THEN 1 ELSE 0 END) / COUNT(*)) AS percentage FROM matches;
```

---
| 18 | brutal | **FAIL** | 4.32s | 0.0025s |

### Question 18 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 4.32s
- **Execution latency:** 0.0025s

**Generated SQL:**
```sql
WITH team_matches AS (
    SELECT team1 AS team FROM matches WHERE season = '2023'
    UNION ALL
    SELECT team2 FROM matches WHERE season = '2023'
),
team_wins AS (
    SELECT winner AS team FROM matches WHERE season = '2023' AND winner IS NOT NULL
)
SELECT
    tm.team,
    ROUND(100.0 * SUM(CASE WHEN tw.team IS NOT NULL THEN 1 ELSE 0 END) / COUNT(tm.team), 2) AS win_percentage
FROM team_matches tm
LEFT JOIN team_wins tw ON tm.team = tw.team
GROUP BY tm.team
HAVING COUNT(tm.team) >= 5
ORDER BY win_percentage DESC
LIMIT 1;
```

---
| 19 | brutal | **FAIL** | 10.29s | 0.2288s |

### Question 19 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 10.29s
- **Execution latency:** 0.2288s

**Generated SQL:**
```sql
SELECT d.bowler AS bowler, d.player_dismissed AS batter, COUNT(*) AS dismissals
FROM deliveries d
WHERE d.is_wicket = '1' AND d.player_dismissed IS NOT NULL
GROUP BY d.bowler, d.player_dismissed
ORDER BY dismissals DESC
LIMIT 1;
```

---
| 20 | brutal | **FAIL** | 6.59s | 0.0810s |

### Question 20 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 6.59s
- **Execution latency:** 0.0810s

**Generated SQL:**
```sql
WITH first_innings AS (
    SELECT
        match_id,
        SUM(CAST(total_runs AS INTEGER)) AS first_total,
        MIN(batting_team) AS first_team
    FROM deliveries
    WHERE inning = '1'
    GROUP BY match_id
)
SELECT AVG(first_total) AS average_first_innings_total
FROM first_innings
JOIN matches ON matches.id = first_innings.match_id
WHERE matches.winner <> first_innings.first_team;
```

---

### Model Summary
- **Correct:** 11/20
- **Execution accuracy:** 55.00%

---

===========================================================================
MODEL: Qwen-3.8-27B
PROVIDER: GROQ
MODEL ID: qwen/qwen3.8-27b
===========================================================================

## Model: Qwen-3.8-27B
- **Provider:** GROQ
- **Model ID:** `qwen/qwen3.8-27b`

| Question | Difficulty | Verdict | Generation | Execution |
|---:|---|---|---:|---:|
| 1 | hard | **PASS** | 0.31s | 0.0525s |

### Question 1 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.31s
- **Execution latency:** 0.0525s

**Generated SQL:**
```sql
SELECT 
    SUM(CAST(d.total_runs AS REAL)) / COUNT(DISTINCT d.match_id) AS average_runs_per_match
FROM 
    deliveries d;
```

---
| 2 | hard | **FAIL** | 0.55s | 0.2696s |

### Question 2 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.55s
- **Execution latency:** 0.2696s

**Generated SQL:**
```sql
WITH batter_runs AS (
    SELECT 
        d.batter,
        SUM(CAST(d.batsman_runs AS INTEGER)) AS total_runs,
        SUM(CASE WHEN CAST(d.batsman_runs AS INTEGER) IN (4, 6) THEN CAST(d.batsman_runs AS INTEGER) ELSE 0 END) AS boundary_runs
    FROM deliveries d
    GROUP BY d.batter
    HAVING SUM(CAST(d.batsman_runs AS INTEGER)) >= 500
)
SELECT 
    br.batter,
    ROUND(100.0 * br.boundary_runs / br.total_runs, 2) AS boundary_percentage
FROM batter_runs br
ORDER BY boundary_percentage DESC
LIMIT 1;
```

---
| 3 | hard | **FAIL** | 0.25s | 0.3116s |

### Question 3 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.25s
- **Execution latency:** 0.3116s

**Generated SQL:**
```sql
SELECT COUNT(DISTINCT T1.batter)
FROM deliveries AS T1
JOIN matches AS T2 ON T1.match_id = T2.id
GROUP BY T1.batter
HAVING SUM(T1.batsman_runs) >= 1000;
```

---
| 4 | hard | **FAIL** | 0.23s | 0.1494s |

### Question 4 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.23s
- **Execution latency:** 0.1494s

**Generated SQL:**
```sql
SELECT bowler, COUNT(*) AS ball_count FROM deliveries WHERE extras_type IS NULL OR extras_type NOT IN ('wide', 'noball') GROUP BY bowler ORDER BY ball_count DESC LIMIT 1
```

---
| 5 | hard | **PASS** | 0.23s | 0.1525s |

### Question 5 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.23s
- **Execution latency:** 0.1525s

**Generated SQL:**
```sql
SELECT
    d.batter,
    SUM(CAST(d.batsman_runs AS INTEGER)) AS runs
FROM
    deliveries d
GROUP BY
    d.match_id,
    d.batter
ORDER BY
    runs DESC
LIMIT 1;
```

---
| 6 | hard | **FAIL** | 0.30s | 0.1010s |

### Question 6 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.30s
- **Execution latency:** 0.1010s

**Generated SQL:**
```sql
SELECT
    d.batting_team AS team,
    COUNT(*) AS wins
FROM deliveries d
JOIN matches m ON d.match_id = m.id
WHERE d.inning = '1'
  AND m.winner IS NOT NULL
  AND m.winner <> d.batting_team
GROUP BY d.batting_team
ORDER BY wins DESC
LIMIT 1;
```

---
| 7 | hard | **FAIL** | 0.21s | 0.0829s |

### Question 7 — hard
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.21s
- **Execution latency:** 0.0829s

**Generated SQL:**
```sql
SELECT SUM(CAST(total_runs AS INTEGER)) AS total_runs
FROM deliveries
WHERE CAST(over AS INTEGER) BETWEEN 0 AND 5;
```

---
| 8 | hard | **PASS** | 0.28s | 0.0713s |

### Question 8 — hard
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.28s
- **Execution latency:** 0.0713s

**Generated SQL:**
```sql
SELECT
    d.batter,
    SUM(CAST(d.batsman_runs AS INTEGER)) AS total_runs
FROM
    deliveries d
WHERE
    CAST(d.over AS INTEGER) BETWEEN 15 AND 19
GROUP BY
    d.batter
ORDER BY
    total_runs DESC
LIMIT 1;
```

---
| 9 | brutal | **FAIL** | 0.51s | 0.1553s |

### Question 9 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.51s
- **Execution latency:** 0.1553s

**Generated SQL:**
```sql
WITH batter_stats AS (
    SELECT
        d.batter,
        SUM(CASE WHEN d.extras_type IS NULL OR d.extras_type = '' THEN CAST(d.batsman_runs AS INTEGER) ELSE 0 END) AS runs_off_bat,
        SUM(CASE WHEN d.extras_type IS NULL OR d.extras_type = '' THEN 1 ELSE 0 END) AS legal_balls
    FROM deliveries d
    GROUP BY d.batter
    HAVING SUM(CASE WHEN d.extras_type IS NULL OR d.extras_type = '' THEN CAST(d.batsman_runs AS INTEGER) ELSE 0 END) >= 300
)
SELECT
    batter,
    (runs_off_bat * 100.0) / legal_balls AS strike_rate
FROM batter_stats
ORDER BY strike_rate DESC
LIMIT 1;
```

---
| 10 | brutal | **FAIL** | 0.33s | 0.1427s |

### Question 10 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.33s
- **Execution latency:** 0.1427s

**Generated SQL:**
```sql
SELECT 
    d.bowler,
    SUM(CAST(d.total_runs AS REAL)) / (COUNT(*) / 6.0) AS economy
FROM 
    deliveries d
WHERE 
    d.extras_type IS NULL OR d.extras_type NOT IN ('wide', 'noball')
GROUP BY 
    d.bowler
HAVING 
    COUNT(*) >= 1000
ORDER BY 
    economy ASC
LIMIT 1;
```

---
| 11 | brutal | **FAIL** | 0.40s | 0.0629s |

### Question 11 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 0.40s
- **Execution latency:** 0.0629s

**Generated SQL:**
```sql
SELECT 
    d.bowler,
    SUM(CAST(d.total_runs AS REAL)) / COUNT(d.player_dismissed) AS bowling_average
FROM 
    deliveries d
WHERE 
    d.is_wicket = '1'
    AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field')
GROUP BY 
    d.bowler
HAVING 
    COUNT(d.player_dismissed) >= 30
ORDER BY 
    bowling_average ASC
LIMIT 1;
```

---
| 12 | brutal | **PASS** | 0.42s | 0.2090s |

### Question 12 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 0.42s
- **Execution latency:** 0.2090s

**Generated SQL:**
```sql
WITH team_runs AS (
    SELECT
        m.season,
        d.batting_team AS team,
        SUM(CAST(d.total_runs AS INTEGER)) AS total_runs
    FROM deliveries d
    JOIN matches m ON d.match_id = m.id
    GROUP BY m.season, d.batting_team
),
ranked AS (
    SELECT
        season,
        team,
        total_runs,
        ROW_NUMBER() OVER (PARTITION BY season ORDER BY total_runs DESC) AS rn
    FROM team_runs
)
SELECT
    season,
    team,
    total_runs
FROM ranked
WHERE rn = 1
ORDER BY season;
```

---
| 13 | brutal | **PASS** | 5.43s | 0.1512s |

### Question 13 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 5.43s
- **Execution latency:** 0.1512s

**Generated SQL:**
```sql
SELECT 
    d.batter,
    SUM(CAST(d.batsman_runs AS INTEGER)) * 1.0 / COUNT(DISTINCT d.match_id) AS average_runs_per_match
FROM deliveries d
GROUP BY d.batter
HAVING COUNT(DISTINCT d.match_id) >= 30
ORDER BY average_runs_per_match DESC
LIMIT 1;
```

---
| 14 | brutal | **FAIL** | 8.43s | 0.0593s |

### Question 14 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 8.43s
- **Execution latency:** 0.0593s

**Generated SQL:**
```sql
SELECT
  m.winner AS winning_team,
  d.total_runs AS runs
FROM matches m
JOIN deliveries d ON m.id = d.match_id
WHERE m.winner IS NOT NULL
  AND m.winner != m.toss_winner
  AND d.inning = '2'
ORDER BY CAST(d.total_runs AS INTEGER) DESC
LIMIT 1;
```

---
| 15 | brutal | **PASS** | 2.35s | 0.0670s |

### Question 15 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 2.35s
- **Execution latency:** 0.0670s

**Generated SQL:**
```sql
SELECT 
    d.bowler,
    COUNT(*) AS wicket_count
FROM 
    deliveries d
WHERE 
    d.is_wicket = '1'
    AND d.over IN ('15', '16', '17', '18', '19')
    AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field')
GROUP BY 
    d.bowler
ORDER BY 
    wicket_count DESC
LIMIT 1;
```

---
| 16 | brutal | **FAIL** | N/A | N/A |

### Question 16 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: RateLimitError: Error code: 429 - {'error': {'message': 'Rate limit reached for model `qwen/qwen3.8-27b` in organization `org_01kdg8cywef0wb12apv433fby3` service tier `on_demand` on output tokens per minute (OTPM): Limit 1000, Used 897, Requested 134. Please try again in 1.859999999s. Need more tokens? Upgrade to Dev Tier today at https://console.groq.com/settings/billing', 'type': 'tokens', 'code': 'rate_limit_exceeded'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 17 | brutal | **PASS** | 2.34s | 0.0037s |

### Question 17 — brutal
- **Verdict:** PASS
- **Reason:** match
- **Generation latency:** 2.34s
- **Execution latency:** 0.0037s

**Generated SQL:**
```sql
SELECT 
  CAST(SUM(CASE WHEN m.toss_decision = 'field' AND m.winner = m.toss_winner THEN 1 ELSE 0 END) AS FLOAT) * 100 / COUNT(*) AS percentage
FROM matches m;
```

---
| 18 | brutal | **FAIL** | 3.90s | 0.0031s |

### Question 18 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 3.90s
- **Execution latency:** 0.0031s

**Generated SQL:**
```sql
WITH team_stats AS (
    SELECT 
        CASE 
            WHEN m.team1 = m.winner THEN m.team1
            WHEN m.team2 = m.winner THEN m.team2
        END AS team,
        COUNT(*) AS total_matches,
        SUM(CASE WHEN m.winner IS NOT NULL THEN 1 ELSE 0 END) AS wins
    FROM matches m
    WHERE m.season = '2023'
      AND m.winner IS NOT NULL
    GROUP BY 
        CASE 
            WHEN m.team1 = m.winner THEN m.team1
            WHEN m.team2 = m.winner THEN m.team2
        END
),
team_totals AS (
    SELECT 
        CASE 
            WHEN m.team1 = m.winner THEN m.team1
            WHEN m.team2 = m.winner THEN m.team2
            ELSE m.team1
        END AS team,
        COUNT(*) AS total_matches
    FROM matches m
    WHERE m.season = '2023'
    GROUP BY 
        CASE 
            WHEN m.team1 = m.winner THEN m.team1
            WHEN m.team2 = m.winner THEN m.team2
            ELSE m.team1
        END
)
SELECT 
    ts.team,
    ROUND(100.0 * ts.wins / tt.total_matches, 2) AS win_percentage
FROM team_stats ts
JOIN team_totals tt ON ts.team = tt.team
WHERE tt.total_matches >= 5
ORDER BY win_percentage DESC
LIMIT 1;
```

---
| 19 | brutal | **FAIL** | 7.39s | 0.0412s |

### Question 19 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 7.39s
- **Execution latency:** 0.0412s

**Generated SQL:**
```sql
SELECT
    d.bowler,
    d.player_dismissed,
    COUNT(*) AS dismissal_count
FROM deliveries d
WHERE d.is_wicket = '1'
  AND d.player_dismissed IS NOT NULL
GROUP BY d.bowler, d.player_dismissed
ORDER BY dismissal_count DESC
LIMIT 1;
```

---
| 20 | brutal | **FAIL** | 9.39s | 0.0393s |

### Question 20 — brutal
- **Verdict:** FAIL
- **Reason:** mismatch
- **Generation latency:** 9.39s
- **Execution latency:** 0.0393s

**Generated SQL:**
```sql
SELECT AVG(CAST(d.total_runs AS INTEGER))
FROM deliveries d
JOIN matches m ON d.match_id = m.id
WHERE d.inning = '1'
  AND m.winner = d.bowling_team;
```

---

### Model Summary
- **Correct:** 7/20
- **Execution accuracy:** 35.00%

---

===========================================================================
MODEL: Llama-3.3-70B
PROVIDER: GROQ
MODEL ID: llama-3.3-70b-versatile
===========================================================================

## Model: Llama-3.3-70B
- **Provider:** GROQ
- **Model ID:** `llama-3.3-70b-versatile`

| Question | Difficulty | Verdict | Generation | Execution |
|---:|---|---|---:|---:|
| 1 | hard | **FAIL** | N/A | N/A |

### Question 1 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 2 | hard | **FAIL** | N/A | N/A |

### Question 2 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 3 | hard | **FAIL** | N/A | N/A |

### Question 3 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 4 | hard | **FAIL** | N/A | N/A |

### Question 4 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 5 | hard | **FAIL** | N/A | N/A |

### Question 5 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 6 | hard | **FAIL** | N/A | N/A |

### Question 6 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 7 | hard | **FAIL** | N/A | N/A |

### Question 7 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 8 | hard | **FAIL** | N/A | N/A |

### Question 8 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 9 | brutal | **FAIL** | N/A | N/A |

### Question 9 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 10 | brutal | **FAIL** | N/A | N/A |

### Question 10 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 11 | brutal | **FAIL** | N/A | N/A |

### Question 11 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 12 | brutal | **FAIL** | N/A | N/A |

### Question 12 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 13 | brutal | **FAIL** | N/A | N/A |

### Question 13 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 14 | brutal | **FAIL** | N/A | N/A |

### Question 14 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 15 | brutal | **FAIL** | N/A | N/A |

### Question 15 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 16 | brutal | **FAIL** | N/A | N/A |

### Question 16 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 17 | brutal | **FAIL** | N/A | N/A |

### Question 17 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 18 | brutal | **FAIL** | N/A | N/A |

### Question 18 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 19 | brutal | **FAIL** | N/A | N/A |

### Question 19 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 20 | brutal | **FAIL** | N/A | N/A |

### Question 20 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---

### Model Summary
- **Correct:** 0/20
- **Execution accuracy:** 0.00%

---

===========================================================================
MODEL: Llama-4-Scout-17B
PROVIDER: GROQ
MODEL ID: meta-llama/llama-4-scout-17b-16e-instruct
===========================================================================

## Model: Llama-4-Scout-17B
- **Provider:** GROQ
- **Model ID:** `meta-llama/llama-4-scout-17b-16e-instruct`

| Question | Difficulty | Verdict | Generation | Execution |
|---:|---|---|---:|---:|
| 1 | hard | **FAIL** | N/A | N/A |

### Question 1 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 2 | hard | **FAIL** | N/A | N/A |

### Question 2 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 3 | hard | **FAIL** | N/A | N/A |

### Question 3 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 4 | hard | **FAIL** | N/A | N/A |

### Question 4 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 5 | hard | **FAIL** | N/A | N/A |

### Question 5 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 6 | hard | **FAIL** | N/A | N/A |

### Question 6 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 7 | hard | **FAIL** | N/A | N/A |

### Question 7 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 8 | hard | **FAIL** | N/A | N/A |

### Question 8 — hard
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 9 | brutal | **FAIL** | N/A | N/A |

### Question 9 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 10 | brutal | **FAIL** | N/A | N/A |

### Question 10 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 11 | brutal | **FAIL** | N/A | N/A |

### Question 11 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 12 | brutal | **FAIL** | N/A | N/A |

### Question 12 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 13 | brutal | **FAIL** | N/A | N/A |

### Question 13 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 14 | brutal | **FAIL** | N/A | N/A |

### Question 14 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 15 | brutal | **FAIL** | N/A | N/A |

### Question 15 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 16 | brutal | **FAIL** | N/A | N/A |

### Question 16 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 17 | brutal | **FAIL** | N/A | N/A |

### Question 17 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 18 | brutal | **FAIL** | N/A | N/A |

### Question 18 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 19 | brutal | **FAIL** | N/A | N/A |

### Question 19 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---
| 20 | brutal | **FAIL** | N/A | N/A |

### Question 20 — brutal
- **Verdict:** FAIL
- **Reason:** gen_error: NotFoundError: Error code: 404 - {'error': {'message': 'The model `meta-llama/llama-4-scout-17b-16e-instruct` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
- **Generation latency:** N/A
- **Execution latency:** N/A

**Generated SQL:**
```sql
-- No SQL generated
```

---

### Model Summary
- **Correct:** 0/20
- **Execution accuracy:** 0.00%

---

# Final Scoreboard
| Model | Correct | Total | Execution Accuracy | Status |
|---|---:|---:|---:|---|
| GPT-OSS-20B | 10 | 20 | 50.00% | Completed |
| GPT-OSS-120B | 11 | 20 | 55.00% | Completed |
| Qwen-3.8-27B | 7 | 20 | 35.00% | Completed |
| Llama-3.3-70B | 0 | 20 | 0.00% | Completed |
| Llama-4-Scout-17B | 0 | 20 | 0.00% | Completed |

# Output Files
- `eval_results.csv` — structured per-question results
- `eval_results.md` — complete Markdown evaluation report

Evaluation completed.
