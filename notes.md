# Issues and fixes
- pip.exe blocked by Windows App Control -> used `python -m pip`
- Typed .gitignore contents into terminal by mistake -> created the file in VS Code instead
- to_csv failed, data folder missing -> added os.makedirs("data", exist_ok=True)
- Air quality forecast had 5-6 missing values in one run, 0 in the next -> pipeline must always impute (step 12)
- Location: weather grid 31.529, 74.390; air quality grid 31.600, 74.300 (~11 km apart, both in Lahore) -> accepted for merging
- Air quality API forecast is 5 days (120 h), weather is 7 days (168 h) -> used inner merge on time
- Air quality API supports start_date/end_date for Lahore (tested 1-7 Dec 2026, 0 missing)
- Backfill: 2024-12-01 to 2026-12-12, 17,808 hourly rows, 0 missing values, no time gaps. Fetched month by month.