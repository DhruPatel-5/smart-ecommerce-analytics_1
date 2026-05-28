import pandas as pd
from sqlalchemy import create_engine

from urllib.parse import quote_plus

DB_USER = "postgres"
DB_PASSWORD = quote_plus("Dhru")
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_analytics"

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# CREATE DATABASE CONNECTION
engine = create_engine(DATABASE_URL)

print("✅ Connected to PostgreSQL")

# =========================
# LOAD DATASETS
# =========================

customers = pd.read_csv("data/raw/olist_customers_dataset.csv")
orders = pd.read_csv("data/raw/olist_orders_dataset.csv")
products = pd.read_csv("data/raw/olist_products_dataset.csv")
payments = pd.read_csv("data/raw/olist_order_payments_dataset.csv")
reviews = pd.read_csv("data/raw/olist_order_reviews_dataset.csv")
order_items = pd.read_csv("data/raw/olist_order_items_dataset.csv")

print("✅ Datasets Loaded")

# =========================
# BASIC CLEANING
# =========================

customers.drop_duplicates(inplace=True)
orders.drop_duplicates(inplace=True)
products.drop_duplicates(inplace=True)

print("✅ Duplicate Records Removed")

# =========================
# HANDLE NULL VALUES
# =========================

# Fill numeric columns with 0
numeric_cols = products.select_dtypes(include=['float64', 'int64']).columns
products[numeric_cols] = products[numeric_cols].fillna(0)

# Fill string columns with 'Unknown'
string_cols = products.select_dtypes(include=['object', 'string']).columns
products[string_cols] = products[string_cols].fillna('Unknown')

print("✅ Missing Values Handled")

# =========================
# LOAD TO POSTGRESQL
# =========================

customers.to_sql(
    "customers",
    engine,
    if_exists="replace",
    index=False
)

orders.to_sql(
    "orders",
    engine,
    if_exists="replace",
    index=False
)

products.to_sql(
    "products",
    engine,
    if_exists="replace",
    index=False
)

payments.to_sql(
    "payments",
    engine,
    if_exists="replace",
    index=False
)

reviews.to_sql(
    "reviews",
    engine,
    if_exists="replace",
    index=False
)

order_items.to_sql(
    "order_items",
    engine,
    if_exists="replace",
    index=False
)

print("✅ All Data Loaded Into PostgreSQL Successfully!")