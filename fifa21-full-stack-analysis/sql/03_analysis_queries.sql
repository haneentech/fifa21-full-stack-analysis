-- =============================================================
-- FIFA 21 Player Database — Business Analysis Queries
-- =============================================================
-- Run against sql/fifa21.db. Each query answers a specific
-- business/scouting question and is used downstream to build the
-- BI dashboard and the summary CSVs in data/processed/.
-- =============================================================


-- Q1. Top 10 most valuable players on the market
SELECT p.name, p.club, p.nationality, r.ova, r.value_eur
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
ORDER BY r.value_eur DESC
LIMIT 10;


-- Q2. Best "value for wage" players — high rating relative to salary
-- (minimum wage filter avoids divide-by-tiny-number distortion from youth players)
SELECT p.name, p.club, r.ova, r.wage_eur, r.value_eur, r.value_to_wage_ratio
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
WHERE r.wage_eur >= 10000 AND r.ova >= 80
ORDER BY r.value_to_wage_ratio DESC
LIMIT 15;


-- Q3. Squad value by club (top 15 clubs)
SELECT p.club,
       COUNT(*)                    AS squad_size,
       ROUND(SUM(r.value_eur))     AS total_squad_value_eur,
       ROUND(AVG(r.ova), 1)        AS avg_overall_rating
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
GROUP BY p.club
ORDER BY total_squad_value_eur DESC
LIMIT 15;


-- Q4. Average overall rating and count of players by nationality (min 50 players)
SELECT p.nationality,
       COUNT(*)              AS player_count,
       ROUND(AVG(r.ova), 1)  AS avg_overall_rating,
       ROUND(AVG(r.value_eur)) AS avg_value_eur
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
GROUP BY p.nationality
HAVING COUNT(*) >= 50
ORDER BY avg_overall_rating DESC
LIMIT 15;


-- Q5. Rating and value by primary position
SELECT p.primary_position,
       COUNT(*)                 AS player_count,
       ROUND(AVG(r.ova), 1)     AS avg_ova,
       ROUND(AVG(r.value_eur))  AS avg_value_eur,
       ROUND(AVG(r.wage_eur))   AS avg_wage_eur
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
GROUP BY p.primary_position
ORDER BY avg_value_eur DESC;


-- Q6. Age curve: how does rating and value change with age?
SELECT p.age,
       COUNT(*)                 AS player_count,
       ROUND(AVG(r.ova), 1)     AS avg_ova,
       ROUND(AVG(r.pot), 1)     AS avg_potential,
       ROUND(AVG(r.value_eur))  AS avg_value_eur
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
GROUP BY p.age
ORDER BY p.age;


-- Q7. Free agents worth watching — decent rating, zero contract commitment
SELECT p.name, p.age, p.nationality, p.primary_position, r.ova, r.pot
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
WHERE p.is_free_agent = 1
ORDER BY r.ova DESC
LIMIT 15;


-- Q8. Contract expiring in 2021 with high overall rating (short-term targets)
SELECT p.name, p.club, p.contract_end, r.ova, r.value_eur
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
WHERE p.contract_end = 2021 AND p.is_free_agent = 0
ORDER BY r.ova DESC
LIMIT 15;


-- Q9. Highest-potential young players (age <= 21, potential >= 85) — scouting list
SELECT p.name, p.age, p.nationality, p.club, r.ova, r.pot, (r.pot - r.ova) AS growth_room
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
WHERE p.age <= 21 AND r.pot >= 85
ORDER BY r.pot DESC
LIMIT 20;


-- Q10. Physical profile vs. position: average height/weight/BMI by position
SELECT p.primary_position,
       ROUND(AVG(p.height_cm), 1) AS avg_height_cm,
       ROUND(AVG(p.weight_kg), 1) AS avg_weight_kg,
       ROUND(AVG(p.bmi), 1)       AS avg_bmi
FROM dim_players p
GROUP BY p.primary_position
ORDER BY avg_height_cm DESC;


-- Q11. Work-rate combinations: does effort correlate with defensive skill?
SELECT p.attack_work_rate, p.defense_work_rate,
       COUNT(*) AS player_count,
       ROUND(AVG(s.standing_tackle), 1) AS avg_standing_tackle,
       ROUND(AVG(s.interceptions), 1)   AS avg_interceptions
FROM dim_players p
JOIN fact_skills s ON p.id = s.id
GROUP BY p.attack_work_rate, p.defense_work_rate
ORDER BY avg_interceptions DESC;


-- Q12. Social buzz vs. performance: do "Hits" (profile views) track with rating?
SELECT
    CASE
        WHEN r.ova >= 85 THEN '85+'
        WHEN r.ova >= 75 THEN '75-84'
        WHEN r.ova >= 65 THEN '65-74'
        ELSE 'Under 65'
    END AS rating_tier,
    COUNT(*)                       AS player_count,
    ROUND(AVG(r.hits_numeric), 1)  AS avg_hits
FROM fact_ratings r
WHERE r.has_hits_data = 1
GROUP BY rating_tier
ORDER BY avg_hits DESC;


-- Q13. Skill vs. Goalkeeping specialization check (data integrity spot-check):
-- goalkeepers should score near-zero on outfield skills like Finishing
SELECT p.is_goalkeeper,
       ROUND(AVG(s.finishing), 1)   AS avg_finishing,
       ROUND(AVG(s.gk_reflexes), 1) AS avg_gk_reflexes
FROM dim_players p
JOIN fact_skills s ON p.id = s.id
GROUP BY p.is_goalkeeper;


-- Q14. Loan market snapshot: players currently out on loan, by parent-club value
SELECT p.club AS loan_club, COUNT(*) AS players_on_loan,
       ROUND(AVG(r.ova), 1) AS avg_ova
FROM dim_players p
JOIN fact_ratings r ON p.id = r.id
WHERE p.is_on_loan = 1
GROUP BY p.club
ORDER BY players_on_loan DESC
LIMIT 10;


-- Q15. International reputation vs. actual market value — are "star names" overpriced?
SELECT r.intl_reputation,
       COUNT(*)                    AS player_count,
       ROUND(AVG(r.ova), 1)        AS avg_ova,
       ROUND(AVG(r.value_eur))     AS avg_value_eur
FROM fact_ratings r
GROUP BY r.intl_reputation
ORDER BY r.intl_reputation DESC;
