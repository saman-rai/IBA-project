import pandas as pd
from database import get_connection


def fetch_sales_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    df["DATE"] = pd.to_datetime(df["DATE"])
    df["REVENUE"] = df["QUANTITY"] * df["UNIT_PRICE"]
    return df


def average_order_value(df):
    total_revenue = df["REVENUE"].sum()
    total_orders = df["ORDER_ID"].nunique()
    return round(total_revenue / total_orders, 2) if total_orders else 0


def customer_retention_rate(df):
    customer_orders = df.groupby("CUSTOMER_ID")["ORDER_ID"].nunique()
    returning = (customer_orders > 1).sum()
    total = customer_orders.count()
    return round((returning / total) * 100, 2) if total else 0


def inventory_turnover(df):
    total_units = df["QUANTITY"].sum()
    unique_products = df["PRODUCT_NAME"].nunique()
    avg_inventory = total_units / unique_products if unique_products else 1
    return round(total_units / avg_inventory, 2)


def sales_growth_rate(df):
    df_sorted = df.sort_values("DATE")
    daily = df_sorted.groupby("DATE")["REVENUE"].sum().reset_index()
    if len(daily) < 2:
        return 0
    first_half = daily.iloc[: len(daily) // 2]["REVENUE"].sum()
    second_half = daily.iloc[len(daily) // 2 :]["REVENUE"].sum()
    if first_half == 0:
        return 0
    return round(((second_half - first_half) / first_half) * 100, 2)


def product_performance(df):
    return df.groupby("PRODUCT_NAME").agg(
        TOTAL_QUANTITY=("QUANTITY", "sum"),
        TOTAL_REVENUE=("REVENUE", "sum"),
        ORDER_COUNT=("ORDER_ID", "nunique"),
    ).sort_values("TOTAL_REVENUE", ascending=False).reset_index()


def store_performance(df):
    return df.groupby("STORE_LOCATION").agg(
        TOTAL_REVENUE=("REVENUE", "sum"),
        TOTAL_ORDERS=("ORDER_ID", "nunique"),
        AVG_ORDER=("REVENUE", "mean"),
    ).sort_values("TOTAL_REVENUE", ascending=False).reset_index()


def weather_impact(df):
    return df.groupby("WEATHER").agg(
        TOTAL_REVENUE=("REVENUE", "sum"),
        TOTAL_ORDERS=("ORDER_ID", "nunique"),
        AVG_QUANTITY=("QUANTITY", "mean"),
    ).reset_index()


def category_breakdown(df):
    return df.groupby("CATEGORY").agg(
        TOTAL_QUANTITY=("QUANTITY", "sum"),
        TOTAL_REVENUE=("REVENUE", "sum"),
    ).sort_values("TOTAL_REVENUE", ascending=False).reset_index()


def daily_sales_trend(df):
    return df.groupby("DATE")["REVENUE"].sum().reset_index().sort_values("DATE")


def payment_breakdown(df):
    return df.groupby("PAYMENT_METHOD").agg(
        TOTAL_REVENUE=("REVENUE", "sum"),
        ORDER_COUNT=("ORDER_ID", "nunique"),
    ).reset_index()


def calculate_all_kpis():
    df = fetch_sales_df()
    return {
        "avg_order_value": average_order_value(df),
        "customer_retention_rate": customer_retention_rate(df),
        "inventory_turnover": inventory_turnover(df),
        "sales_growth_rate": sales_growth_rate(df),
        "total_revenue": round(df["REVENUE"].sum(), 2),
        "total_orders": df["ORDER_ID"].nunique(),
        "total_customers": df["CUSTOMER_ID"].nunique(),
        "total_products": df["PRODUCT_NAME"].nunique(),
        "total_stores": df["STORE_LOCATION"].nunique(),
    }
