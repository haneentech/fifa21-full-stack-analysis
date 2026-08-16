# FIFA 21 — Cleaning Up the Mess (Full-Stack Analytics Pipeline)

Okay, so I got my hands on this insanely chaotic 18,979-row FIFA 21 dataset. Instead of just importing it into a notebook, making three bar charts, and pretending everything was fine, I decided to build a full, end-to-end data pipeline. We are talking raw data wrangling in Python, modeling it into a real SQL database, writing 15 analytical queries, and building a custom BI dashboard to flex the insights. 

No shortcuts, no fake clean data — just a proper production-style workflow from scratch!

![Pipeline](docs/pipeline_diagram.png)

---

## Why I Actually Built This

Look, most portfolio projects stop at "here's a CSV, I plotted a scatter plot!" But in the real world, data is messy, stakeholders want interactive dashboards, and engineers want clean SQL databases. 

I wanted to show the whole journey:
Raw messy file $\rightarrow$ Python cleaning magic $\rightarrow$ Normalized SQLite database $\rightarrow$ Interactive BI dashboard $\rightarrow$ Business insights you can actually act on.

Every stage here is a real, independent artifact that actually runs — not just a random cell left unexecuted in Jupyter!

---

## Live Dashboard Preview

![Dashboard preview](images/dashboard_hero.png)

You can literally just open [`dashboard/fifa21_dashboard.html`](dashboard/fifa21_dashboard.html) in your browser right now — zero servers, zero installs, and it even works offline. Chart.js is built right into it!

---

## The Pipeline Architecture

| Stage | What I Used | What Went Down | Output File |
|---|---|---|---|
| **1. Raw Data** | — | Raw Sofifa export with 18,979 players & 77 columns of chaos. | `data/raw/fifa21_raw_data_v2.csv` |
| **2. Clean & Wrangle** | Python (`pandas`) | Fixed unit conversions, currency strings, split nightmarish contract fields, engineered new features. | `data/processed/fifa21_cleaned.csv`[cite: 3] |
| **3. Load & Model** | SQL (`SQLite`) | Normalized into 3 clean tables and ran 15 analytical queries[cite: 3]. | `sql/fifa21.db`[cite: 3] |
| **4. Visualize** | HTML/JS Dashboard | Built a custom UI with KPIs, quick filters, 6 charts, and player tables[cite: 3]. | `dashboard/fifa21_dashboard.html`[cite: 3] |
| **5. Insights** | Brainpower | Synthesized real scouting/market findings[cite: 3]. | You're reading it![cite: 3] |

---

## How Bad Was the Raw Data? (Spilling the Tea)

Honestly, this dataset tried to ruin my week[cite: 3]. Here are some of the wild things hiding in the raw export[cite: 3]:

* **Mixed Unit Systems in ONE Column:** Most heights and weights were in metric ("170cm", "72kg"), but randomly ~40 rows were in imperial ("5'11\"", "183lbs")[cite: 3]! If you hit that with a simple `.astype(int)`, Python will literally throw a fit[cite: 3].
* **Currency as Strings:** `Value`, `Wage`, and `Release Clause` were formatted like `"€103.5M"`[cite: 3]. You can't average or sum a string, so I had to parse all those 'M's and 'K's out[cite: 3].
* **The Contract Column Was an Identity Crisis:** It mixed date ranges ("2004 ~ 2021"), loan statuses ("Jun 30, 2021 On Loan"), and free agents ("Free") all in one text string[cite: 3]! 
* **Encoding Nightmares:** If you don't load this with the right encoding, every accented player name and euro sign instantly turns into unreadable garbage symbols[cite: 3].
* **~14% Missing Data in `Hits`:** Instead of blindly filling nulls with zero or the mean, I added a missingness flag so "unpopular" and "no data collected" wouldn't get confused[cite: 3].

Full breakdown of how I fixed every single issue: **[`notebooks/01_data_cleaning.ipynb`](notebooks/01_data_cleaning.ipynb)**[cite: 3].

---

## The Hot Takes (Key Analytical Insights)

| # | What the Data Showed | Query Reference |
|---|---|---|
| 1 | **Liverpool has the most expensive squad in the world (€1.28B)**, even though Real Madrid has a higher average player rating[cite: 3]. Value $\neq$ pure rating[cite: 3]! | `Q3`[cite: 3] |
| 2 | The best "value-for-wage" steals aren't famous forwards — they are goalkeepers and full-backs like Donnarumma, Grimaldo, and Onana[cite: 3]. | `Q2`[cite: 3] |
| 3 | Players hit their peak overall rating around **age 30–32**, but their *potential* ceiling is basically set by age 21[cite: 3]. The gap between current rating & potential is what defines a true prospect[cite: 3]! | `Q6`, `Q9`[cite: 3] |
| 4 | The "High" defensive work-rate tag isn't just a vibe — players with it statistically record significantly higher tackles and interceptions[cite: 3]. | `Q11`[cite: 3] |
| 5 | **International Reputation is a massive hype tax.** 5-star reputation players average **€63M**, while 1-star players average **€1.9M**, even when their ratings are similar[cite: 3]! | `Q15`[cite: 3] |
| 6 | **Sanity Check Passed:** Goalkeepers averaged 11.2 in outfield "Finishing" vs 66.2 in "GK Reflexes"[cite: 3]. Proof that my data cleaning didn't accidentally mix up player positions[cite: 3]! | `Q13`[cite: 3] |

Want to see all 15 SQL queries? Check out **[`sql/03_analysis_queries.sql`](sql/03_analysis_queries.sql)**[cite: 3].

---

## Project Structure