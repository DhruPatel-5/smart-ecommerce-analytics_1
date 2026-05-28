from sqlalchemy import create_engine

DB_USER = "postgres"
DB_PASSWORD = "Dhru"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_analytics"

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

print("Connecting to:")
print(DATABASE_URL)

try:
    engine = create_engine(DATABASE_URL)

    with engine.connect() as connection:
        print("✅ PostgreSQL Connected Successfully!")

except Exception as e:
    print("❌ Connection Failed")
    print(e)