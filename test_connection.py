from sqlalchemy import create_engine, text

# Update with the actual password and DB name you want to use
DATABASE_URL = "postgresql+psycopg2://postgres:kiit123@localhost:5432/test_db1"

engine = create_engine(DATABASE_URL)

with engine.connect() as connection:
    result = connection.execute(text("SELECT datname FROM pg_database;"))
    print("Databases on server:")
    for row in result:
        print(row)
