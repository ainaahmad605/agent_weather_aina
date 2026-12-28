import os
from dotenv import load_dotenv
import hopsworks

load_dotenv()   # reads your .env file

project = hopsworks.login(
    host=os.getenv("HOPSWORKS_HOST"),
    project=os.getenv("HOPSWORKS_PROJECT"),
    api_key_value=os.getenv("HOPSWORKS_API_KEY"),
)

fs = project.get_feature_store()
print("Connected to:", project.name)
print("Feature store:", fs.name)