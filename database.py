# database.py
import pyodbc
import pandas as pd

# Your SQL Server connection details
SERVER = 'DESKTOP-PRMGS4A\\SQLEXPRESS'
DATABASE = 'BioScoutDB'
DRIVER = 'ODBC Driver 17 for SQL Server'  # Make sure this is installed

def get_connection():
    conn_str = f'DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;'
    return pyodbc.connect(conn_str)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Create 'observations' table if it doesn't exist
    cursor.execute('''
    IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'observations')
    BEGIN
        CREATE TABLE observations (
            id INT IDENTITY(1,1) PRIMARY KEY,
            species_name NVARCHAR(255),
            common_name NVARCHAR(255),
            date_observed DATE,
            latitude FLOAT,
            longitude FLOAT,
            location NVARCHAR(255),
            image_path NVARCHAR(255),
            notes NVARCHAR(MAX),
            source NVARCHAR(255),
            created_at DATETIME DEFAULT GETDATE()
        )
    END
    ''')

    # Create 'species' table if it doesn't exist
    cursor.execute('''
    IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'species')
    BEGIN
        CREATE TABLE species (
            id INT IDENTITY(1,1) PRIMARY KEY,
            scientific_name NVARCHAR(255) UNIQUE,
            common_name NVARCHAR(255),
            category NVARCHAR(100),
            status NVARCHAR(100),
            description NVARCHAR(MAX)
        )
    END
    ''')

    conn.commit()
    conn.close()

def df_to_db(df, table_name):
    conn = get_connection()
    cursor = conn.cursor()

    # Dynamically insert each row
    for index, row in df.iterrows():
        columns = ', '.join(row.index)
        placeholders = ', '.join(['?' for _ in row])
        values = tuple(row)
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        cursor.execute(sql, values)

    conn.commit()
    conn.close()

def query_db(query, params=None):
    conn = get_connection()
    if params:
        df = pd.read_sql(query, conn, params=params)
    else:
        df = pd.read_sql(query, conn)
    conn.close()
    return df
