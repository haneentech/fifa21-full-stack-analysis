"""
Load the cleaned FIFA 21 CSV into a normalized SQLite database.
Splits the single wide table into dim_players / fact_ratings / fact_skills
per the schema in 01_schema.sql.
"""

import sqlite3
import pandas as pd

DB_PATH = "../sql/fifa21.db"
CSV_PATH = "../data/processed/fifa21_cleaned.csv"
SCHEMA_PATH = "01_schema.sql"

df = pd.read_csv(CSV_PATH)

# --- Build dim_players -------------------------------------------------
dim_players = df.rename(columns={
    "ID": "id", "Name": "name", "LongName": "long_name", "Nationality": "nationality",
    "Age": "age", "Club": "club", "Positions": "positions",
    "Primary_Position": "primary_position", "Best Position": "best_position",
    "Preferred Foot": "preferred_foot", "Height_cm": "height_cm", "Weight_kg": "weight_kg",
    "BMI": "bmi", "Joined": "joined", "Contract_Start": "contract_start",
    "Contract_End": "contract_end", "Contract_Length_Years": "contract_length_years",
    "Is_On_Loan": "is_on_loan", "Is_Free_Agent": "is_free_agent",
    "Loan_Date_End": "loan_date_end", "Is_Goalkeeper": "is_goalkeeper",
    "A/W": "attack_work_rate", "D/W": "defense_work_rate",
})[[
    "id", "name", "long_name", "nationality", "age", "club", "positions",
    "primary_position", "best_position", "preferred_foot", "height_cm", "weight_kg",
    "bmi", "joined", "contract_start", "contract_end", "contract_length_years",
    "is_on_loan", "is_free_agent", "loan_date_end", "is_goalkeeper",
    "attack_work_rate", "defense_work_rate",
]]

# --- Build fact_ratings --------------------------------------------------
fact_ratings = df.rename(columns={
    "ID": "id", "OVA": "ova", "POT": "pot", "BOV": "bov",
    "Value_EUR": "value_eur", "Wage_EUR": "wage_eur",
    "Release Clause_EUR": "release_clause_eur", "Value_to_Wage_Ratio": "value_to_wage_ratio",
    "Weak_Foot": "weak_foot", "Skill_Moves": "skill_moves",
    "Intl_Reputation": "intl_reputation", "Total Stats": "total_stats",
    "Base Stats": "base_stats", "Hits_Numeric": "hits_numeric",
    "Has_Hits_Data": "has_hits_data", "PAC": "pac", "SHO": "sho", "PAS": "pas",
    "DRI": "dri", "DEF": "def", "PHY": "phy",
})[[
    "id", "ova", "pot", "bov", "value_eur", "wage_eur", "release_clause_eur",
    "value_to_wage_ratio", "weak_foot", "skill_moves", "intl_reputation",
    "total_stats", "base_stats", "hits_numeric", "has_hits_data",
    "pac", "sho", "pas", "dri", "def", "phy",
]]

# --- Build fact_skills -----------------------------------------------------
fact_skills = df.rename(columns={
    "ID": "id", "Crossing": "crossing", "Finishing": "finishing",
    "Heading Accuracy": "heading_accuracy", "Short Passing": "short_passing",
    "Volleys": "volleys", "Dribbling": "dribbling", "Curve": "curve",
    "FK Accuracy": "fk_accuracy", "Long Passing": "long_passing",
    "Ball Control": "ball_control", "Acceleration": "acceleration",
    "Sprint Speed": "sprint_speed", "Agility": "agility", "Reactions": "reactions",
    "Balance": "balance", "Shot Power": "shot_power", "Jumping": "jumping",
    "Stamina": "stamina", "Strength": "strength", "Long Shots": "long_shots",
    "Aggression": "aggression", "Interceptions": "interceptions",
    "Positioning": "positioning", "Vision": "vision", "Penalties": "penalties",
    "Composure": "composure", "Marking": "marking", "Standing Tackle": "standing_tackle",
    "Sliding Tackle": "sliding_tackle", "GK Diving": "gk_diving",
    "GK Handling": "gk_handling", "GK Kicking": "gk_kicking",
    "GK Positioning": "gk_positioning", "GK Reflexes": "gk_reflexes",
})[[
    "id", "crossing", "finishing", "heading_accuracy", "short_passing", "volleys",
    "dribbling", "curve", "fk_accuracy", "long_passing", "ball_control",
    "acceleration", "sprint_speed", "agility", "reactions", "balance",
    "shot_power", "jumping", "stamina", "strength", "long_shots",
    "aggression", "interceptions", "positioning", "vision", "penalties",
    "composure", "marking", "standing_tackle", "sliding_tackle",
    "gk_diving", "gk_handling", "gk_kicking", "gk_positioning", "gk_reflexes",
]]

# --- Build the database ------------------------------------------------------
conn = sqlite3.connect(DB_PATH)
with open(SCHEMA_PATH) as f:
    conn.executescript(f.read())

dim_players.to_sql("dim_players", conn, if_exists="append", index=False)
fact_ratings.to_sql("fact_ratings", conn, if_exists="append", index=False)
fact_skills.to_sql("fact_skills", conn, if_exists="append", index=False)
conn.commit()

# --- Sanity check --------------------------------------------------------------
for table in ["dim_players", "fact_ratings", "fact_skills"]:
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {count} rows")

conn.close()
print(f"Database written to {DB_PATH}")
