<div align="center">

# 🌽 Kenyan Food Prices Pipeline

**An end-to-end data pipeline that turns 20 years of Kenyan market price records into clean, trustworthy, dashboard-ready insight.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?logo=apacheairflow&logoColor=white)
![dbt](https://img.shields.io/badge/dbt%20Core-FF694B?logo=dbt&logoColor=white)
![Metabase](https://img.shields.io/badge/Metabase-509EE3?logo=metabase&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)

Created by **Jackline Jepchumba** · Data Engineering Capstone

</div>

---

## 📌 At a glance

| | |
|---|---|
| **What it is** | A production-style data pipeline built on the Medallion architecture (Bronze → Silver → Gold) |
| **Data** | World Food Programme (WFP) food prices for Kenya: **26,745 records** from **2006 to 2026** |
| **Coverage** | **51 commodities** across **226 markets** in **28 counties** |
| **Output** | A tested star schema in PostgreSQL that powers a Metabase dashboard |
| **Built with** | Python (pandas, SQLAlchemy) · PostgreSQL · dbt Core · Apache Airflow · Metabase |

---

## 💡 Why this project matters

Food price swings are a daily reality for millions of Kenyan households. The cost of maize, beans and other staples changes from month to month and from county to county.

The World Food Programme records these prices, but the raw files are hard to work with. Answering a simple question like *"What is happening to maize prices in Nairobi?"* means hours of manual cleaning first.

This pipeline does that work automatically. It **collects, cleans, organises and tests** the data, so the answer is a few clicks away on a dashboard.

### Who it helps

| Audience | How they use it |
|---|---|
| 🏛️ **Policymakers** | Track inflation on staple foods and the impact of subsidies |
| 🤝 **NGOs & humanitarian agencies** | Target food-assistance programmes to the counties that need them most |
| 🛒 **Traders & SACCOs** | Time purchases and set prices using real market trends |

---

## ⚙️ How it works

The pipeline follows the **Medallion architecture**, an industry pattern in which data is refined in stages, each one more trustworthy than the last.

```mermaid
flowchart LR
    A["📄 <b>Raw</b><br/>WFP CSV file"] --> B["🥉 <b>Bronze</b><br/>raw_food_prices<br/><i>extract.py</i>"]
    B --> C["🥈 <b>Silver</b><br/>silver_food_prices<br/><i>clean.py</i>"]
    C --> D["🥇 <b>Gold</b><br/>Star schema<br/><i>dbt models + tests</i>"]
    D --> E["📊 <b>Insight</b><br/>Metabase dashboard"]
```

| Stage | In plain terms | What happens technically |
|---|---|---|
| 🥉 **Bronze** | *Store an exact copy of the source.* | `extract.py` loads the WFP CSV into the `raw_food_prices` table in PostgreSQL. It only adds rows that are newer than what is already stored. |
| 🥈 **Silver** | *Tidy and enrich it.* | `clean.py` adds `year` and `month` columns, enforces a consistent column layout and writes to `silver_food_prices`. |
| 🥇 **Gold** | *Shape it for analysis and check it.* | dbt builds a star schema of one fact table and three dimension tables, then runs automated data-quality tests. |
| 📊 **Insight** | *Make it visual.* | Metabase reads the Gold tables to chart price trends and compare commodities across counties. |

**Apache Airflow** runs the whole sequence as one workflow (a *DAG*). Each step starts only after the previous one succeeds, and a failed step is retried automatically up to two times.

```mermaid
flowchart LR
    T1["extract_bronze"] --> T2["clean_silver"] --> T3["dbt_run_marts"]
```

---

## 🧱 The Gold layer: a star schema

A **star schema** puts the numbers being measured (prices) in a central *fact* table, surrounded by *dimension* tables that describe them: when, where and what. This makes analytical questions simple to ask and fast to answer.

```mermaid
erDiagram
    fact_prices }o--|| dim_date : "when"
    fact_prices }o--|| dim_market : "where"
    fact_prices }o--|| dim_commodity : "what"

    fact_prices {
        date full_date
        int market_id
        text commodity_name
        text unit
        text pricetype
        text priceflag
        text currency
        numeric price
        numeric usdprice
    }
    dim_date {
        date full_date PK
        int year
        int month
        text month_name
    }
    dim_market {
        int market_id PK
        text market_name
        text admin1
        text admin2
        numeric latitude
        numeric longitude
    }
    dim_commodity {
        int commodity_id
        text commodity_name
        text category
        text unit
    }
```

Built-in dbt tests check that every date and market key is **unique** and **present**, and that no price or commodity name is missing.

---

## ✨ Key features

- **🔁 Incremental loading.** `extract.py` uses a *watermark*, the latest date already in `raw_food_prices` (`MAX(date)`), and loads only rows newer than it. There are no full-table reloads and no duplicate inserts.
- **🏗️ Layered architecture.** Bronze, Silver and Gold are kept separate. Every stage can be inspected, debugged and re-run on its own.
- **🧪 Automated data-quality tests.** dbt schema tests (`unique`, `not_null`) guard the Gold layer before it reaches a dashboard.
- **🗓️ One-click orchestration.** A single Airflow DAG runs the full pipeline in the correct order, with automatic retries.
- **⭐ Analytics-ready modelling.** The star schema follows the dimensional-modelling standard used in data warehouses such as Snowflake and BigQuery.
- **📝 Clear logging.** Every script logs what it read, what it loaded and why it skipped anything, so a run can be audited at a glance.

---

## 🔍 Data quality findings

Profiling the source data before building on it surfaced some useful facts and one important trap.

**✅ The source data is clean at row level.**
- There are no NULLs, no duplicate records, and no whitespace or capitalisation inconsistencies in key text columns.
- Commodity names such as *"Maize"* and *"Maize (white)"* are genuine product variants, not data errors.

**⚠️ Key finding: units change over time.**

The same commodity is priced in different units in different years. Kale, for example, appears per *Bunch*, per *50 KG* and per *KG*.

A naive year-over-year comparison that ignores the unit gives a badly misleading result: an apparent **27,000% increase** in the price of kale.

**The fix:** the analysis groups prices by **(commodity, unit)**, so like is always compared with like.

> This is the kind of issue that silently corrupts reports and decisions. Catching it is a core part of what a reliable pipeline should do.

---

## 🛠️ Tech stack

| Layer | Tool | Role |
|---|---|---|
| Storage | **PostgreSQL** | Holds the Bronze, Silver and Gold tables |
| Ingestion & cleaning | **Python**: pandas, SQLAlchemy, python-dotenv | Loads and transforms the data; keeps credentials out of the code |
| Modelling & testing | **dbt Core** (dbt-postgres) | Builds the star schema in version-controlled SQL and tests it |
| Orchestration | **Apache Airflow 3** | Schedules and runs the pipeline steps in order |
| Visualisation | **Metabase** | Dashboards for price trends and commodity comparisons |

---

## 📂 Project structure

```text
Kenyan_Food_Pipeline/
├── data/
│   └── wfp_food_prices_ken.csv     # Source data: WFP Kenya food prices
├── scripts/
│   ├── extract.py                  # Bronze: incremental CSV → PostgreSQL load
│   └── clean.py                    # Silver: derive year/month, enforce schema
├── dbt/kenyan_food_dbt/
│   └── models/
│       ├── staging/                # Source definition + stg_food_prices
│       └── marts/                  # Gold: fact_prices, dim_date, dim_market, dim_commodity + tests
├── airflow/
│   └── dags/food_pipeline_dag.py   # Orchestrates extract → clean → dbt run
├── dashboards/                     # Metabase application data
└── requirements.txt                # Pinned Python dependencies
```

---

## 🚀 Getting started

### Prerequisites
- Python 3.10+
- A running PostgreSQL instance
- Git

### 1. Clone and install

```bash
git clone https://github.com/JacklineJepchumba/Kenyan_Food_Pipeline.git
cd Kenyan_Food_Pipeline
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure the database connection

Create a `.env` file in the project root. It is already listed in `.gitignore`, so your credentials stay private.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password
```

### 3. Run the pipeline

You can run each stage by hand:

```bash
python scripts/extract.py          # Bronze
python scripts/clean.py            # Silver
cd dbt/kenyan_food_dbt
dbt run && dbt test                # Gold + data-quality tests
```

To run it with **Airflow**, set `PROJECT_DIR` in `airflow/dags/food_pipeline_dag.py` to your project path. Then trigger the `kenyan_food_pipeline` DAG from the Airflow UI.

> dbt reads its connection settings from a `kenyan_food_dbt` profile in `~/.dbt/profiles.yml`. Point it at the same PostgreSQL database.

---

## 🧭 Challenges and lessons learned

- **Inconsistent units across years.** Price comparisons are only valid within the same unit, which led to the *(commodity, unit)* grouping described above.
- **Inconsistent market naming across years.** Market names needed a standardisation pass before they could be compared reliably.
- **Balancing test strictness.** dbt tests had to be strict enough to catch real problems without failing on known gaps in the WFP data.
- **Safe re-runs.** The incremental load logic is designed so a re-run does not insert the same rows twice.

---

## 🔭 What's next

- [ ] Run Airflow on a server with a regular schedule instead of manual triggers
- [ ] Add county-level drill-downs to the Metabase dashboard
- [ ] Add a `price_per_kg` measure so prices in different units can be compared directly
- [ ] Add custom dbt tests for negative prices, orphaned keys and out-of-range dates
- [ ] Build aggregate marts such as *Monthly Average Price per County*

---

## 🙏 Acknowledgements

Data: [World Food Programme: Kenya Food Prices](https://data.humdata.org/dataset/wfp-food-prices-for-kenya), via the Humanitarian Data Exchange (HDX).

---

<div align="center">

### Created by Jackline Jepchumba

BSc. Computer Science · The Catholic University of Eastern Africa<br/>
Data Engineering Capstone

[![GitHub](https://img.shields.io/badge/GitHub-JacklineJepchumba-181717?logo=github)](https://github.com/JacklineJepchumba)

*If you found this project interesting, a ⭐ on the repo is appreciated, and I'm always happy to connect.*

</div>
