import os
from dotenv import load_dotenv
import hopsworks

load_dotenv()


def get_feature_store():
    project = hopsworks.login(
        host=os.getenv("HOPSWORKS_HOST"),
        project=os.getenv("HOPSWORKS_PROJECT"),
        api_key_value=os.getenv("HOPSWORKS_API_KEY"),
    )
    return project, project.get_feature_store()


def add_keys(df):
    """Keys + safe types for Hopsworks."""
    df = df.copy()

    # 1) Lahore local time -> UTC (Hopsworks stores time in UTC)
    df["time"] = df["time"].dt.tz_localize("Asia/Karachi").dt.tz_convert("UTC")

    # 2) All numbers as float, so hourly inserts never change a column's type
    num_cols = df.select_dtypes("number").columns
    df[num_cols] = df[num_cols].astype("float64")

    # 3) Primary key: city + timestamp (epoch ms)
    df.insert(0, "city", "lahore")
    df.insert(1, "timestamp", df["time"].astype("int64") // 10**6)
    return df


def get_fg(fs, name, description):
    return fs.get_or_create_feature_group(
        name=name,
        version=1,
        primary_key=["city", "timestamp"],
        event_time="time",
        description=description,
        time_travel_format="HUDI",   # Delta fails from Windows
    )