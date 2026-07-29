SELECT DISTINCT
    commodity_id,
    commodity AS commodity_name,
    category,
    unit
FROM {{ ref('stg_food_prices') }}
