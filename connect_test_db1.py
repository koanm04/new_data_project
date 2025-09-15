from sqlalchemy import create_engine, text

# adjust your password
DATABASE_URL = "postgresql+psycopg2://postgres:kiit123@localhost:5432/test_db1"

engine = create_engine(DATABASE_URL)

with engine.connect() as connection:
    print("Tables in public schema of test_db1:")
    result = connection.execute(
        text("""
            SELECT table_name 
            FROM information_schema.tables
            WHERE table_schema='public'
              AND table_type='BASE TABLE'
            ORDER BY table_name;
        """)
    )
    for row in result:
        print(row[0])
