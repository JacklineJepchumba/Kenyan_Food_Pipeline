SELECT DISTINCT
    date AS full_date,
    year,
    month,
    TO_CHAR(date, 'Month') AS month_name
FROM {{ ref('stg_food_prices') }}
