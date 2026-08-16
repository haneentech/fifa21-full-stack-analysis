-- =============================================================
-- FIFA 21 Player Database — Schema
-- =============================================================
-- Design note: the cleaned CSV is one wide table (84 columns).
-- For the SQL layer we normalize it into three related tables so the
-- project demonstrates real relational design, not just a single dump:
--
--   dim_players   -- one row per player: identity, club, physical, contract
--   fact_ratings  -- one row per player: market value & top-line ratings
--   fact_skills   -- one row per player: the 34 detailed skill attributes
--
-- All three share the player ID as a foreign key, joinable 1:1:1.
-- =============================================================

DROP TABLE IF EXISTS fact_skills;
DROP TABLE IF EXISTS fact_ratings;
DROP TABLE IF EXISTS dim_players;

CREATE TABLE dim_players (
    id                      INTEGER PRIMARY KEY,
    name                    TEXT NOT NULL,
    long_name               TEXT,
    nationality             TEXT,
    age                     INTEGER,
    club                    TEXT,
    positions               TEXT,
    primary_position        TEXT,
    best_position           TEXT,
    preferred_foot          TEXT,
    height_cm               REAL,
    weight_kg               REAL,
    bmi                     REAL,
    joined                  TEXT,
    contract_start          INTEGER,
    contract_end            INTEGER,
    contract_length_years   REAL,
    is_on_loan              INTEGER,
    is_free_agent           INTEGER,
    loan_date_end           TEXT,
    is_goalkeeper           INTEGER,
    attack_work_rate        TEXT,
    defense_work_rate       TEXT
);

CREATE TABLE fact_ratings (
    id                      INTEGER PRIMARY KEY,
    ova                     INTEGER,
    pot                     INTEGER,
    bov                     INTEGER,
    value_eur               REAL,
    wage_eur                REAL,
    release_clause_eur      REAL,
    value_to_wage_ratio     REAL,
    weak_foot               INTEGER,
    skill_moves             INTEGER,
    intl_reputation         INTEGER,
    total_stats             INTEGER,
    base_stats              INTEGER,
    hits_numeric            INTEGER,
    has_hits_data           INTEGER,
    pac                     INTEGER,
    sho                     INTEGER,
    pas                     INTEGER,
    dri                     INTEGER,
    def                     INTEGER,
    phy                     INTEGER,
    FOREIGN KEY (id) REFERENCES dim_players(id)
);

CREATE TABLE fact_skills (
    id                      INTEGER PRIMARY KEY,
    crossing                INTEGER,
    finishing               INTEGER,
    heading_accuracy        INTEGER,
    short_passing           INTEGER,
    volleys                 INTEGER,
    dribbling               INTEGER,
    curve                   INTEGER,
    fk_accuracy             INTEGER,
    long_passing            INTEGER,
    ball_control            INTEGER,
    acceleration            INTEGER,
    sprint_speed            INTEGER,
    agility                 INTEGER,
    reactions               INTEGER,
    balance                 INTEGER,
    shot_power               INTEGER,
    jumping                 INTEGER,
    stamina                 INTEGER,
    strength                INTEGER,
    long_shots               INTEGER,
    aggression               INTEGER,
    interceptions            INTEGER,
    positioning               INTEGER,
    vision                   INTEGER,
    penalties                 INTEGER,
    composure                 INTEGER,
    marking                   INTEGER,
    standing_tackle           INTEGER,
    sliding_tackle             INTEGER,
    gk_diving                 INTEGER,
    gk_handling               INTEGER,
    gk_kicking                 INTEGER,
    gk_positioning              INTEGER,
    gk_reflexes                 INTEGER,
    FOREIGN KEY (id) REFERENCES dim_players(id)
);

CREATE INDEX idx_players_club ON dim_players(club);
CREATE INDEX idx_players_nationality ON dim_players(nationality);
CREATE INDEX idx_ratings_ova ON fact_ratings(ova);
CREATE INDEX idx_ratings_value ON fact_ratings(value_eur);
