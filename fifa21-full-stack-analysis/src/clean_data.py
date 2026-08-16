"""
FIFA 21 Raw Data — Cleaning & Wrangling
=========================================
Transforms the messy raw Sofifa export into an analysis-ready dataset.

Raw data problems fixed here:
- Non-standard column name for Overall rating ('↓OVA' -> 'OVA')
- Club names padded with leading newline characters
- Height/Weight stored as strings with units, in TWO different unit systems
  ('170cm' metric for most rows, but "5'11\"" / '183lbs' imperial for ~40 rows)
- Value / Wage / Release Clause stored as strings with currency symbol
  and K/M magnitude suffixes ('€103.5M')
- Contract stored as a single free-text field mixing three different
  formats: "2004 ~ 2021", "Jun 30, 2021 On Loan", "Free"
- Star-rating columns (W/F, SM, IR) stored as 'N ★' strings
- Hits stored as a string with a 'K' suffix for thousands, and ~14% missing
- Positions stored as a single comma-separated string
"""

import re
import numpy as np
import pandas as pd


def money_to_float(value: str) -> float:
    """Convert '€103.5M' / '€560K' / '€0' style strings to a float in euros."""
    if pd.isna(value):
        return np.nan
    s = str(value).replace("€", "").strip()
    if s in ("", "0"):
        return 0.0
    multiplier = 1
    if s.endswith("M"):
        multiplier = 1_000_000
        s = s[:-1]
    elif s.endswith("K"):
        multiplier = 1_000
        s = s[:-1]
    try:
        return float(s) * multiplier
    except ValueError:
        return np.nan


def hits_to_int(value) -> float:
    """Convert Hits column ('771', '1.6K', NaN) to a numeric count."""
    if pd.isna(value):
        return np.nan
    s = str(value).strip()
    if s.endswith("K"):
        return float(s[:-1]) * 1_000
    try:
        return float(s)
    except ValueError:
        return np.nan


def star_to_int(value) -> float:
    """Convert 'N ★' rating strings to a plain integer N."""
    if pd.isna(value):
        return np.nan
    digits = re.findall(r"\d+", str(value))
    return int(digits[0]) if digits else np.nan


def height_to_cm(value: str) -> float:
    """
    Convert a Height value to centimeters.
    Two raw formats exist in this dataset:
      "170cm"   -> metric, most rows
      "5'11\""  -> imperial feet/inches, ~40 rows (mostly UK/US-listed players)
    """
    s = str(value).strip()
    if s.endswith("cm"):
        return float(s.replace("cm", ""))
    match = re.match(r"(\d+)'(\d+)\"?", s)
    if match:
        feet, inches = int(match.group(1)), int(match.group(2))
        return round((feet * 12 + inches) * 2.54, 1)
    return np.nan


def weight_to_kg(value: str) -> float:
    """
    Convert a Weight value to kilograms.
    Two raw formats exist in this dataset:
      "72kg"    -> metric, most rows
      "183lbs"  -> imperial pounds, ~40 rows
    """
    s = str(value).strip()
    if s.endswith("kg"):
        return float(s.replace("kg", ""))
    if s.endswith("lbs"):
        return round(float(s.replace("lbs", "")) * 0.453592, 1)
    return np.nan


def parse_contract(value: str):
    """
    Split the free-text Contract field into three clean fields:
      - contract_start (int year, NaN if not applicable)
      - contract_end   (int year, NaN if not applicable)
      - is_on_loan     (bool)
      - is_free_agent  (bool)
    Handles three raw formats:
      "2004 ~ 2021"            -> normal contract
      "Jun 30, 2021 On Loan"   -> on loan, contract_end = 2021
      "Free"                   -> free agent, no club contract
    """
    s = str(value).strip()
    if s == "Free":
        return pd.Series([np.nan, np.nan, False, True])
    if "On Loan" in s:
        year_match = re.search(r"(\d{4})", s)
        end_year = int(year_match.group(1)) if year_match else np.nan
        return pd.Series([np.nan, end_year, True, False])
    if "~" in s:
        start, end = [x.strip() for x in s.split("~")]
        return pd.Series([int(start), int(end), False, False])
    return pd.Series([np.nan, np.nan, False, False])


def clean_fifa21(raw_path: str) -> pd.DataFrame:
    """Load the raw Sofifa FIFA 21 export and return a fully cleaned DataFrame."""

    df = pd.read_csv(raw_path, encoding="utf-8", low_memory=False)

    # --- 1. Column name fix -------------------------------------------------
    df = df.rename(columns={"↓OVA": "OVA"})

    # --- 2. Drop columns not useful for analysis -----------------------------
    df = df.drop(columns=["photoUrl", "playerUrl"])

    # --- 3. Text field cleanup ------------------------------------------------
    df["Club"] = df["Club"].str.strip()
    df["Name"] = df["Name"].str.strip()
    df["LongName"] = df["LongName"].str.strip()

    # --- 4. Height / Weight: two unit systems in the raw data, standardize to metric --
    df["Height_cm"] = df["Height"].apply(height_to_cm)
    df["Weight_kg"] = df["Weight"].apply(weight_to_kg)
    df = df.drop(columns=["Height", "Weight"])

    # --- 5. Monetary fields: € strings -> float euros -------------------------
    for col in ["Value", "Wage", "Release Clause"]:
        df[col + "_EUR"] = df[col].apply(money_to_float)
    df = df.drop(columns=["Value", "Wage", "Release Clause"])

    # --- 6. Contract: split into structured fields -----------------------------
    df[["Contract_Start", "Contract_End", "Is_On_Loan", "Is_Free_Agent"]] = (
        df["Contract"].apply(parse_contract)
    )
    df = df.drop(columns=["Contract"])

    # --- 7. Dates: parse to real datetime types ---------------------------------
    df["Joined"] = pd.to_datetime(df["Joined"], format="%b %d, %Y", errors="coerce")
    df["Loan_Date_End"] = pd.to_datetime(df["Loan Date End"], format="%b %d, %Y", errors="coerce")
    df = df.drop(columns=["Loan Date End"])

    # --- 8. Star-rating columns: 'N ★' -> int ------------------------------------
    for col in ["W/F", "SM", "IR"]:
        df[col] = df[col].apply(star_to_int)
    df = df.rename(columns={"W/F": "Weak_Foot", "SM": "Skill_Moves", "IR": "Intl_Reputation"})

    # --- 9. Hits: string + 'K' suffix -> numeric, flag missing --------------------
    df["Hits_Numeric"] = df["Hits"].apply(hits_to_int)
    df["Has_Hits_Data"] = df["Hits_Numeric"].notna()
    df["Hits_Numeric"] = df["Hits_Numeric"].fillna(0).astype(int)
    df = df.drop(columns=["Hits"])

    # --- 10. Positions: keep raw list + a clean primary position -------------------
    df["Positions"] = df["Positions"].str.strip()
    df["Primary_Position"] = df["Positions"].str.split(",").str[0].str.strip()

    # --- 11. Derived / business fields ------------------------------------------
    df["Contract_Length_Years"] = df["Contract_End"] - df["Contract_Start"]
    df["Value_to_Wage_Ratio"] = np.where(
        df["Wage_EUR"] > 0, df["Value_EUR"] / df["Wage_EUR"], np.nan
    )
    df["BMI"] = df["Weight_kg"] / ((df["Height_cm"] / 100) ** 2)
    df["Is_Goalkeeper"] = df["Best Position"] == "GK"

    # --- 12. Data quality checks --------------------------------------------------
    assert df["ID"].is_unique, "Duplicate player IDs found"
    assert df["Age"].between(14, 55).all(), "Implausible age values found"
    assert (df["OVA"].between(1, 99)).all(), "Overall rating out of FIFA's 1-99 scale"

    return df


if __name__ == "__main__":
    cleaned = clean_fifa21("../data/raw/fifa21_raw_data_v2.csv")
    print(f"Cleaned shape: {cleaned.shape}")
    print(cleaned.dtypes)
    cleaned.to_csv("../data/processed/fifa21_cleaned.csv", index=False)
    print("Saved to data/processed/fifa21_cleaned.csv")
