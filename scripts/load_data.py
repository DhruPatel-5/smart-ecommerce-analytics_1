from sqlalchemy import create_engine
import pandas as pd

DB_USER = "postgres"
DB_PASSWORD = "Dhru"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_analytics"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)

customers_df = pd.read_csv("data/customers.csv")
products_df = pd.read_csv("data/products.csv")
orders_df = pd.read_csv("data/orders.csv")

customers_df.to_sql("customers", engine, if_exists="append", index=False)
products_df.to_sql("products", engine, if_exists="append", index=False)
orders_df.to_sql("orders", engine, if_exists="append", index=False)

print("✅ Data Loaded Into PostgreSQL!")