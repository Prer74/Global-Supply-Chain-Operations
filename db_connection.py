import streamlit as st
from sqlalchemy import create_engine, URL


def get_connection():

    config = st.secrets["mysql"]

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=config["user"],
        password=config["password"],
        host=config["host"],
        port=config["port"],
        database=config["database"]
    )

    engine = create_engine(connection_url)

    return engine