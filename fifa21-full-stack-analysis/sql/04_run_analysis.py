"""
Run every query in 03_analysis_queries.sql against fifa21.db,
print results for verification, and export the aggregates that
feed the BI dashboard into data/processed/.
"""

import sqlite3
import re
import pandas as pd

conn = sqlite3.connect("fifa21.db")

with open("03_analysis_queries.sql") as f:
    sql_text = f.read()

# Split into individual queries using the '-- Qn.' markers
blocks = re.split(r"(?=-- Q\d+\.)", sql_text)
blocks = [b for b in blocks if b.strip().startswith("-- Q")]

print(f"Found {len(blocks)} queries.\n")

for block in blocks:
    header = block.splitlines()[0]
    query = block.strip()
    df = pd.read_sql_query(query, conn)
    print("=" * 70)
    print(header)
    print("=" * 70)
    print(df.head(6).to_string(index=False))
    print(f"... ({len(df)} rows total)\n")

# --- Export the aggregates the dashboard needs -----------------------------
exports = {
    "club_summary.csv": """
        SELECT p.club,
               COUNT(*) AS squad_size,
               ROUND(SUM(r.value_eur)) AS total_squad_value_eur,
               ROUND(AVG(r.ova), 1) AS avg_overall_rating,
               ROUND(AVG(r.wage_eur)) AS avg_wage_eur
        FROM dim_players p JOIN fact_ratings r ON p.id = r.id
        GROUP BY p.club
        ORDER BY total_squad_value_eur DESC
    """,
    "nationality_summary.csv": """
        SELECT p.nationality,
               COUNT(*) AS player_count,
               ROUND(AVG(r.ova), 1) AS avg_overall_rating,
               ROUND(AVG(r.value_eur)) AS avg_value_eur
        FROM dim_players p JOIN fact_ratings r ON p.id = r.id
        GROUP BY p.nationality
        HAVING COUNT(*) >= 20
        ORDER BY avg_overall_rating DESC
    """,
    "position_summary.csv": """
        SELECT p.primary_position,
               COUNT(*) AS player_count,
               ROUND(AVG(r.ova), 1) AS avg_ova,
               ROUND(AVG(r.value_eur)) AS avg_value_eur,
               ROUND(AVG(r.wage_eur)) AS avg_wage_eur,
               ROUND(AVG(p.height_cm), 1) AS avg_height_cm,
               ROUND(AVG(p.weight_kg), 1) AS avg_weight_kg
        FROM dim_players p JOIN fact_ratings r ON p.id = r.id
        GROUP BY p.primary_position
        ORDER BY avg_value_eur DESC
    """,
    "age_curve.csv": """
        SELECT p.age,
               COUNT(*) AS player_count,
               ROUND(AVG(r.ova), 1) AS avg_ova,
               ROUND(AVG(r.pot), 1) AS avg_potential,
               ROUND(AVG(r.value_eur)) AS avg_value_eur
        FROM dim_players p JOIN fact_ratings r ON p.id = r.id
        GROUP BY p.age
        ORDER BY p.age
    """,
    "top_players.csv": """
        SELECT p.name, p.club, p.nationality, p.age, p.primary_position,
               r.ova, r.pot, r.value_eur, r.wage_eur
        FROM dim_players p JOIN fact_ratings r ON p.id = r.id
        ORDER BY r.value_eur DESC
        LIMIT 100
    """,
}

for filename, query in exports.items():
    df = pd.read_sql_query(query, conn)
    df.to_csv(f"../data/processed/{filename}", index=False)
    print(f"Exported {filename}: {df.shape}")

conn.close()
