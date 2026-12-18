import sys, os
sys.path.append(os.path.abspath("."))   # lets Python find the src folder

from src.fetch import fetch_all

df = fetch_all("2026-12-01", "2026-12-07")
print(df.shape)
print(df.head())