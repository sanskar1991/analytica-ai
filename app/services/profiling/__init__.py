"""
Profiling services:

- Column stats (dtype, nulls, uniques, min/max, top values)
- Semantic inference (date/id/metric/category/text/bool)
- Dataset summary builder (plain-English summary)

These outputs feed the metadata layer (stored in SQLite as JSON).
"""
