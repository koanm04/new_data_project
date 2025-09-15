import argparse
from faker import Faker
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# -------------------------------
# STEP 1: Setup Faker
# -------------------------------
faker = Faker()

# -------------------------------
# STEP 2: Create tables if not exist
# -------------------------------
def create_tables(engine):
    table_queries = [
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            address TEXT
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            category VARCHAR(50),
            price NUMERIC
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES customers(customer_id),
            product_id INT REFERENCES products(product_id),
            order_date TIMESTAMP,
            quantity INT
        );
        """
    ]
    with engine.connect() as conn:
        for query in table_queries:
            conn.execute(text(query))
        conn.commit()
    print("✅ Tables created (if not already present).")

# -------------------------------
# STEP 3: Populate sample data
# -------------------------------
def populate_data(engine, rows):
    try:
        with engine.connect() as conn:
            # Insert Customers
            for _ in range(rows):
                conn.execute(
                    text("INSERT INTO customers (name, email, address) VALUES (:name, :email, :address)"),
                    {"name": faker.name(), "email": faker.email(), "address": faker.address()}
                )

            # Insert Products
            for _ in range(rows):
                conn.execute(
                    text("INSERT INTO products (name, category, price) VALUES (:name, :category, :price)"),
                    {"name": faker.word(), "category": faker.word(), "price": round(faker.random_number(digits=4)/100, 2)}
                )

            # Insert Orders
            for _ in range(rows):
                conn.execute(
                    text("INSERT INTO orders (customer_id, product_id, order_date, quantity) VALUES (:customer_id, :product_id, :order_date, :quantity)"),
                    {
                        "customer_id": faker.random_int(min=1, max=rows),
                        "product_id": faker.random_int(min=1, max=rows),
                        "order_date": faker.date_time_this_year(),
                        "quantity": faker.random_int(min=1, max=10)
                    }
                )

            conn.commit()
        print(f"✅ Inserted {rows} rows into each table successfully.")

    except SQLAlchemyError as e:
        print("❌ Error inserting data:", e)

# -------------------------------
# STEP 4: Main Execution
# -------------------------------
def main():
    parser = argparse.ArgumentParser(description="Populate core dimension tables with sample data.")
    parser.add_argument("--db_url", required=True, help="Database connection string (SQLAlchemy format)")
    parser.add_argument("--rows", type=int, default=10, help="Number of rows to insert in each table")
    args = parser.parse_args()

    engine = create_engine(args.db_url)

    # Create tables
    create_tables(engine)

    # Populate data
    populate_data(engine, args.rows)

if __name__ == "__main__":
    main()
