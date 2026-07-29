# Kenyan Food Prices — Medallion Data Pipeline

## Data Quality Notes
- Source data (WFP Kenya food prices) had zero NULLs, zero duplicate records, and no whitespace/casing inconsistencies in key text columns.
- Commodity names like "Maize" vs "Maize (white)" are legitimate product variants, not data errors.
- **Key finding:** commodities are priced in inconsistent units across time (e.g., Kale priced in "Bunch", "50 KG", and "KG" across different years). Naive percentage-change calculations across years without controlling for unit produced misleading results (e.g., an apparent 27,000% increase in Kale prices). Corrected analysis groups by (commodity, unit) to ensure valid comparisons.

## Incremental Loading
extract.py uses a watermark (MAX(date) in raw_food_prices) to only load rows newer than what's already loaded, avoiding full-table reloads and duplicate inserts.
