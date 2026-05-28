from faker import Faker
import pandas as pd
import random

fake = Faker()

customers = []

for _ in range(100):
    customers.append({
        "name": fake.name(),
        "city": fake.city(),
        "age": random.randint(18, 60)
    })

customers_df = pd.DataFrame(customers)

products = []

categories = ["Electronics", "Fashion", "Home", "Sports"]

for _ in range(20):
    products.append({
        "product_name": fake.word().capitalize(),
        "category": random.choice(categories),
        "price": round(random.uniform(100, 5000), 2)
    })

products_df = pd.DataFrame(products)

orders = []

for _ in range(300):
    quantity = random.randint(1, 5)
    price = random.uniform(100, 5000)

    orders.append({
        "customer_id": random.randint(1, 100),
        "product_id": random.randint(1, 20),
        "quantity": quantity,
        "revenue": round(quantity * price, 2),
        "order_date": fake.date_this_year()
    })

orders_df = pd.DataFrame(orders)

customers_df.to_csv("data/customers.csv", index=False)
products_df.to_csv("data/products.csv", index=False)
orders_df.to_csv("data/orders.csv", index=False)

print("✅ Fake Data Generated!")