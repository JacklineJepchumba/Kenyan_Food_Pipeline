# 🥇 kenyan_food_dbt: the Gold layer

This dbt project turns the cleaned **Silver** data (`silver_food_prices`) into an analytics-ready **star schema** and tests it before anything reaches a dashboard.

It is one stage of the [Kenyan Food Prices Pipeline](../../README.md). Created by **Jackline Jepchumba**.

---

## How the models fit together

```mermaid
flowchart LR
    S[("silver_food_prices<br/><i>source</i>")] --> STG["stg_food_prices<br/><i>staging</i>"]
    STG --> F["fact_prices"]
    STG --> D1["dim_date"]
    STG --> D2["dim_market"]
    STG --> D3["dim_commodity"]
```

| Model | Layer | What it contains |
|---|---|---|
| `stg_food_prices` | Staging | A one-to-one view of `silver_food_prices`. It is the single entry point every other model builds on. |
| `fact_prices` | Mart | One row per price observation: date, market, commodity, unit, price type, currency, price in KES and in USD |
| `dim_date` | Mart | Each distinct date with its year, month and month name |
| `dim_market` | Mart | Each market with its region (`admin1`), county (`admin2`) and GPS coordinates |
| `dim_commodity` | Mart | Each commodity with its category and unit of sale |

Model files live in [`models/staging`](models/staging) and [`models/marts`](models/marts).

---

## Data-quality tests

Defined in [`models/marts/schema.yml`](models/marts/schema.yml):

| Model | Column | Tests |
|---|---|---|
| `dim_date` | `full_date` | `unique`, `not_null` |
| `dim_market` | `market_id` | `unique`, `not_null` |
| `dim_commodity` | `commodity_name` | `not_null` |
| `fact_prices` | `price` | `not_null` |

---

## Running it

dbt expects a profile named `kenyan_food_dbt` in `~/.dbt/profiles.yml` that points at the pipeline's PostgreSQL database:

```yaml
kenyan_food_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      port: 5432
      user: your_user
      password: your_password
      dbname: your_database
      schema: public
      threads: 4
```

Then, from this folder:

```bash
dbt debug   # check the connection
dbt run     # build the staging and mart models
dbt test    # run the data-quality tests
```

In the full pipeline, Airflow runs `dbt run` automatically as the `dbt_run_marts` task, after the Bronze and Silver steps succeed.
