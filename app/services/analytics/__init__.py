"""
Analytics services: safe computation layer.

Goal:
- Convert user intent (or LLM plan) into safe, bounded computations.
- Use DuckDB for fast SQL-style analytics on CSV/Parquet.
- Fall back to Pandas when needed.

This package does NOT execute arbitrary code.
"""
