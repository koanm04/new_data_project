import random
from datetime import datetime
from faker import Faker
from sqlalchemy import create_engine, MetaData, inspect
from sqlalchemy.orm import sessionmaker

fake = Faker()

# ------------------------------
# 1. Connect to DB
# ------------------------------
DB_URL = "postgresql+psycopg2://postgres:kiit123@localhost:5432/test_db1"
engine = create_engine(DB_URL)
Session = sessionmaker(bind=engine)
session = Session()

metadata = MetaData()
metadata.reflect(bind=engine)
inspector = inspect(engine)

# ------------------------------
# 2. Dimension ID cache (for FKs)
# ------------------------------
id_cache = {}

def load_foreign_keys():
    """Cache IDs from all dimension tables"""
    for tname, table in metadata.tables.items():
        if "dimension" in tname:  # only dimensions
            rows = session.execute(table.select().limit(200)).fetchall()
            if rows:
                # use row._mapping for dict-like access
                id_cache[tname] = {
                    col: [row._mapping[col] for row in rows if row._mapping[col] is not None]
                    for col in table.columns.keys()
                }

load_foreign_keys()

# ------------------------------
# 3. Data generators by type
# ------------------------------
def fake_value(col, fk_map=None):
    ctype = str(col["type"]).lower()

    # Primary Keys → int
    if col.get("primary_key"):
        return random.randint(1, 1_000_000)

    # Foreign Key → choose from cached IDs
    if fk_map and col["name"] in fk_map:
        ref_table, ref_column = fk_map[col["name"]]
        if ref_table in id_cache and ref_column in id_cache[ref_table]:
            return random.choice(id_cache[ref_table][ref_column])
        return random.randint(1, 9999)  # fallback

    # Type-based rules
    if "int" in ctype:
        return random.randint(1, 1000)
    if "char" in ctype or "text" in ctype:
        return fake.word()
    if "bool" in ctype:
        return random.choice([True, False])
    if "date" in ctype or "time" in ctype:
        return fake.date_time_between(start_date="-3y", end_date="now")
    if "float" in ctype or "numeric" in ctype or "double" in ctype:
        return round(random.uniform(1, 1000), 2)

    # Default: string
    return fake.word()

# ------------------------------
# 4. Insert generator
# ------------------------------
def populate_table(tname, nrows=10):
    table = metadata.tables[tname]
    cols = inspector.get_columns(tname)
    fks = inspector.get_foreign_keys(tname)

    # Build FK map
    fk_map = {}
    for fk in fks:
        for c, rc in zip(fk["constrained_columns"], fk["referred_columns"]):
            fk_map[c] = (fk["referred_table"], rc)

    inserted = 0
    for _ in range(nrows):
        row = {}
        for col in cols:
            if col["autoincrement"] and col.get("primary_key"):
                continue  # let DB handle serial IDs
            row[col["name"]] = fake_value(col, fk_map)
        try:
            session.execute(table.insert().values(**row))
            inserted += 1
        except Exception as e:
            print(f"❌ Failed row in {tname}: {e}\nRow: {row}")
            session.rollback()
            continue

    session.commit()
    print(f"✅ Inserted {inserted}/{nrows} rows into {tname}")

# ------------------------------
# 5. Fact tables to populate
# ------------------------------
fact_tables = [
    "denials_fact_table", "group_host_fact_table", "group_to_group_fact_table",
    "group_user_fact_table", "license_fact_table", "license_server_host",
    "license_server_status", "license_transaction", "license_transaction_hist",
    "process_fact_table", "project_group_fact_table", "project_parent_fact_table",
    "project_usage", "project_user_fact_table", "token_based_transaction",
    "token_based_transaction_hist", "token_based_user_fact",
    "touchpoint_transaction", "touchpoint_transaction_hist",
    "denials_transaction", "denials_transaction_hist", "dongle_transaction",
    "idle_license_transaction", "license_allocation_transaction",
    "license_concurrent_measure", "license_procurement_table",
    "license_quantity_table", "error_log_table"
]

def main():
    for t in fact_tables:
        if t in metadata.tables:
            populate_table(t, nrows=10)
        else:
            print(f"⚠️ Skipping {t}, not found in DB")

if __name__ == "__main__":
    main()
