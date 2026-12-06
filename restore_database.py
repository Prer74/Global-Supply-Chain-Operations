import pandas as pd
from sqlalchemy import create_engine, URL, text
import getpass

# MySQL credentials
password = getpass.getpass("Enter your MySQL root password: ")

# Connect to MySQL server
server_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="127.0.0.1",
    port=3306
)

engine = create_engine(server_url)

# Create database
with engine.connect() as connection:
    connection.execute(text("CREATE DATABASE IF NOT EXISTS apl_logistics"))
    connection.commit()

print("Database created successfully!")

# Read CSV
file_path = "/Users/prerna/Documents/PROJECTS/Unified Mentor/APL_Logistics_Dashboard.csv"

df = pd.read_csv(file_path, encoding="latin1")

print("CSV loaded:", df.shape)

# Recreate calculated columns
df["Delivery Gap"] = (
    df["Days for shipping (real)"] -
    df["Days for shipment (scheduled)"]
)

import numpy as np

df["Delivery Classification"] = np.select(
    [
        df["Delivery Gap"] < 0,
        df["Delivery Gap"] == 0,
        df["Delivery Gap"] > 0
    ],
    ["Early", "On-Time", "Delayed"],
    default="Unknown"
)


# Upload to MySQL
db_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="127.0.0.1",
    port=3306,
    database="apl_logistics"
)

engine = create_engine(db_url)

print("Starting data upload...")

df.to_sql(
    "delivery_analysis",
    engine,
    if_exists="replace",
    index=False,
    chunksize=1000
)

print("Data upload completed successfully!")


# Verify
with engine.connect() as connection:
    result = connection.execute(
        text("SELECT COUNT(*) FROM delivery_analysis")
    )
    print("Total records:", result.scalar())