SELECT DISTINCT
    market_id,
    market AS market_name,
    admin1,
    admin2,
    latitude,
    longitude
FROM {{ ref('stg_food_prices') }}
