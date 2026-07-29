SELECT
    s.date AS full_date,
    s.market_id,
    s.commodity AS commodity_name,
    s.unit,
    s.pricetype,
    s.priceflag,
    s.currency,
    s.price,
    s.usdprice
FROM {{ ref('stg_food_prices') }} s
