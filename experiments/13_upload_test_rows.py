import os
from dotenv import load_dotenv
import pandas as pd
import hopsworks

load_dotenv()
project = hopsworks.login(
    host=os.getenv("HOPSWORKS_HOST"),
    project=os.getenv("HOPSWORKS_PROJECT"),
    api_key_value=os.getenv("HOPSWORKS_API_KEY"),
)
fs = project.get_feature_store()

df = pd.read_csv("data/features.csv", parse_dates=["time"]).head(10)

# Primary key: city + timestamp (a number is safer than a date as a key)
df.insert(0, "city", "lahore")
df.insert(1, "timestamp", df["time"].astype("int64") // 10**6)   # milliseconds

fg = fs.get_or_create_feature_group(
    name="lahore_test_hudi",          # new name (the old one is Delta)
    version=1,
    primary_key=["city", "timestamp"],
    event_time="time",
    description="Test upload: 10 rows",
    time_travel_format="HUDI",        # <- the fix
)
fg.insert(df, write_options={"wait_for_job": True})
print("Uploaded", len(df), "rows")

back = fg.read()
print("Read back:", back.shape)