import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent / "starbucks.db"
EXCEL_PATH = Path(__file__).parent.parent / "Dataset.xlsx"


def load_data_from_excel():
    df = pd.read_excel(EXCEL_PATH, sheet_name="Sheet1", header=1)
    df.dropna(subset=["ORDER ID"], inplace=True)
    df.columns = [c.strip().upper().replace("  ", "_").replace(" ", "_") for c in df.columns]
    df["DATE"] = pd.to_datetime(df["DATE"]).dt.strftime("%Y-%m-%d")
    df["ORDER_ID"] = df["ORDER_ID"].astype(int)
    df["QUANTITY"] = df["QUANTITY"].astype(int)
    df["UNIT_PRICE"] = df["UNIT_PRICE"].astype(float)
    return df


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            PRODUCT_ID TEXT PRIMARY KEY,
            PRODUCT_NAME TEXT NOT NULL,
            CATEGORY TEXT,
            UNIT_PRICE REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            CUSTOMER_ID TEXT PRIMARY KEY,
            MEMBERSHIP_TYPE TEXT DEFAULT 'Regular'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            ORDER_ID INTEGER PRIMARY KEY,
            DATE TEXT NOT NULL,
            STORE_LOCATION TEXT,
            PRODUCT_NAME TEXT,
            CATEGORY TEXT,
            QUANTITY INTEGER,
            UNIT_PRICE REAL,
            CUSTOMER_ID TEXT,
            PAYMENT_METHOD TEXT,
            WEATHER TEXT,
            FOREIGN KEY (CUSTOMER_ID) REFERENCES customers(CUSTOMER_ID)
        )
    """)

    conn.commit()
    return conn


def populate_database(df, conn):
    products = df[["PRODUCT_NAME", "CATEGORY", "UNIT_PRICE"]].drop_duplicates()
    products["PRODUCT_ID"] = ["P" + str(i + 1).zfill(3) for i in range(len(products))]

    product_map = dict(zip(products["PRODUCT_NAME"], products["PRODUCT_ID"]))
    df["PRODUCT_ID"] = df["PRODUCT_NAME"].map(product_map)

    customers = df[["CUSTOMER_ID"]].drop_duplicates()
    customers["MEMBERSHIP_TYPE"] = "Regular"

    conn.executemany(
        "INSERT OR REPLACE INTO products VALUES (?, ?, ?, ?)",
        products[["PRODUCT_ID", "PRODUCT_NAME", "CATEGORY", "UNIT_PRICE"]].values.tolist(),
    )

    conn.executemany(
        "INSERT OR REPLACE INTO customers VALUES (?, ?)",
        customers.values.tolist(),
    )

    conn.executemany(
        """INSERT OR REPLACE INTO sales
           (ORDER_ID, DATE, STORE_LOCATION, PRODUCT_NAME, CATEGORY, QUANTITY, UNIT_PRICE, CUSTOMER_ID, PAYMENT_METHOD, WEATHER)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        df[[
            "ORDER_ID", "DATE", "STORE_LOCATION", "PRODUCT_NAME", "CATEGORY",
            "QUANTITY", "UNIT_PRICE", "CUSTOMER_ID", "PAYMENT_METHOD", "WEATHER"
        ]].values.tolist(),
    )

    conn.commit()
    return product_map


def initialize(force=False):
    if not force and DB_PATH.exists():
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sales")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return conn

    df = load_data_from_excel()
    conn = create_database()
    populate_database(df, conn)
    return conn


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
