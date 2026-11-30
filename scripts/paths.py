"""File locations shared by the analysis stages."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
SOURCE = ROOT / "data/local/india_2024.parquet"
DAYS = ROOT / "data/derived/india_2024.duckdb"
TABS = ROOT / "tabs"
FIGS = ROOT / "figs"
