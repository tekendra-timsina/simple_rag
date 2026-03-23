import redshift_connector
import streamlit as st


def get_connection():
    return redshift_connector.connect(
        host=st.secrets["redshift"]["host"],
        database=st.secrets["redshift"]["database"],
        port=int(st.secrets["redshift"]["port"]),
        user=st.secrets["redshift"]["user"],
        password=st.secrets["redshift"]["password"],
    )


def execute_query(sql: str):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, rows
    finally:
        cursor.close()
        conn.close()
