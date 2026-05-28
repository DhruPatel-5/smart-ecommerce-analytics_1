from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASSWORD = "Dhru"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_analytics"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)

create_customers_table = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    city VARCHAR(100),
    age INT
);
"""

create_products_table = """
CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(100),
    category VARCHAR(100),
    price FLOAT
);
"""

create_orders_table = """
CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT,
    product_id INT,
    quantity INT,
    revenue FLOAT,
    order_date DATE
);
"""

with engine.connect() as conn:
    conn.execute(text(create_customers_table))
    conn.execute(text(create_products_table))
    conn.execute(text(create_orders_table))

    conn.commit()

print("✅ Tables Created Successfully!")