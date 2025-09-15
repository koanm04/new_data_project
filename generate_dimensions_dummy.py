#!/usr/bin/env python3
"""
generate_dimensions_dummy.py

Populate only the dimension tables, schema-aware (respects VARCHAR lengths,
numeric types, timestamps, and some domain-specific columns like currency/country_code).

Usage:
  py generate_dimensions_dummy.py --rows 10
  py generate_dimensions_dummy.py --rows 50

Make sure you have a config.py in the same folder with:
    DATABASE_URL = "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/test_db1"
"""

import argparse
import random
import re
from faker import Faker
from sqlalchemy import create_engine, MetaData, text
from sqlalchemy.sql import insert
from sqlalchemy.exc import SQLAlchemyError

# --- load DB url from config.py ---
try:
    from config import DATABASE_URL as DB_URL
except Exception:
    raise SystemExit("Edit config.py and set DATABASE_URL = 'postgresql+psycopg2://user:pass@host:port/dbname'")

fake = Faker()
engine = create_engine(DB_URL, future=True)
metadata = MetaData()


def safe_python_type(col):
    try:
        return col.type.python_type
    except Exception:
        return None


def is_word_in_name(name, word):
    # match complete word only: avoids 'conversion' matching 'version'
    return re.search(rf'\b{re.escape(word)}\b', name) is not None


def gen_text_for_len(max_len):
    # Faker.text() requires at least 5 chars; for very small fields use pystr
    if max_len is None:
        return fake.text(max_nb_chars=50).strip().replace("\n", " ")
    if max_len < 5:
        return fake.pystr(min_chars=1, max_chars=max_len)
    # generate a readable string but always <= max_len
    return fake.text(max_nb_chars=min(max_len, 200)).strip().replace("\n", " ")[:max_len]


def gen_int_by_sqltype(tstr):
    tstr = tstr.lower()
    if "smallint" in tstr or "int2" in tstr:
        return random.randint(1, 32_000)
    if "bigint" in tstr or "int8" in tstr:
        return random.randint(1, 1_000_000_000)
    # default integer
    return random.randint(1, 1_000_000)


def gen_float_by_sqltype():
    return round(random.uniform(0.01, 10000.0), 2)


def fetch_existing_ids(conn, ref_table_obj, ref_col_name, limit=5000):
    full = f'"{ref_table_obj.schema}"."{ref_table_obj.name}"' if ref_table_obj.schema else f'"{ref_table_obj.name}"'
    q = f'SELECT "{ref_col_name}" FROM {full} LIMIT {limit}'
    rows = conn.execute(text(q)).fetchall()
    return [r[0] for r in rows]


def find_table_by_name(basename):
    for key, table in metadata.tables.items():
        if table.name.lower() == basename.lower():
            return table
    return None


def generate_value_for_column(col, conn=None):
    """
    Generate a value for a column, respecting:
      - SQL type (varchar length, numeric types)
      - name-based domain constraints (currency, country_code, version)
      - avoids accidental substring matches (uses regex for words)
    """
    name = col.name.lower()
    ptype = safe_python_type(col)
    tstr = str(col.type).lower()
    max_len = getattr(col.type, "length", None)

    # --- Primary ID heuristics (non-autoincrement PKs) ---
    if name.endswith("_id") or name == "id":
        # size by SQL type
        return gen_int_by_sqltype(tstr)

    # --- Timestamps / dates ---
    if "ts" in name or "time" in name or "date" in name:
        return fake.date_time_between(start_date='-3y', end_date='now')

    # --- Currency (3-letter) ---
    if "currency" in name:
        # ensure 3-letter code
        return random.choice(["USD", "EUR", "INR", "GBP", "JPY", "AUD", "CAD"])

    # --- Country code: respect column length if present (2 or 3) ---
    if "country_code" in name or name == "countrycode" or name.endswith("_country"):
        if max_len == 2:
            return random.choice(["US", "IN", "DE", "FR", "GB", "CN", "JP", "BR", "ZA"])
        # default choose 3-letter if length >=3
        return random.choice(["USA", "IND", "DEU", "FRA", "GBR", "CHN", "JPN", "BRA", "ZAF"])

    # --- conversion/factor/rate should be numeric ---
    if "conversion" in name or "conversion_factor" in name or "factor" in name or "rate" in name:
        return gen_float_by_sqltype()

    # --- version (match whole word only) ---
    if is_word_in_name(name, "version"):
        return fake.bothify(text="v#.#.#")

    # --- Email / phone / address heuristics ---
    if "email" in name:
        return fake.unique.email()
    if "phone" in name or "mobile" in name:
        return fake.phone_number()
    if "address" in name:
        return gen_text_for_len(max_len or 100)
    if "serial" in name or "serial_no" in name:
        max_len = max_len or 20
        # short serial respecting length
        return fake.bothify(text="SN-####")[:max_len]

    # --- Numeric types by SQL type string fallback ---
    if "double precision" in tstr or "numeric" in tstr or "decimal" in tstr or "real" in tstr:
        return gen_float_by_sqltype()

    # --- Python type based decisions ---
    if ptype is int:
        return gen_int_by_sqltype(tstr)
    if ptype is float:
        return gen_float_by_sqltype()

    # --- Strings: respect VARCHAR(n) length ---
    if ptype is str or "char" in tstr or "text" in tstr:
        # special handling: if field has a domain word like 'name' produce a short name
        if name.endswith("_name") or name == "name" or "name" in name:
            if max_len and max_len < 5:
                return fake.pystr(min_chars=1, max_chars=max_len)
            return fake.name()[: (max_len or 50)]
        if max_len:
            return gen_text_for_len(max_len)
        # no length info -> safe text
        return fake.text(max_nb_chars=50).strip().replace("\n", " ")

    # --- fallback: small string ---
    return fake.pystr(min_chars=1, max_chars=(max_len or 20))


def build_row(conn, table_obj):
    row = {}
    for col in table_obj.columns:
        # skip auto-generated PKs / identity / server defaults
        if col.primary_key and (col.autoincrement or col.server_default is not None or col.default is not None):
            continue

        # handle foreign keys: pick an existing id from the referenced table
        if col.foreign_keys:
            fk = next(iter(col.foreign_keys))
            ref_tbl = fk.column.table
            ref_obj = find_table_by_name(ref_tbl.name)
            if ref_obj is None:
                # referenced table not present in metadata -> raise so user can fix mapping
                raise RuntimeError(f"Referenced table {ref_tbl.name} not found for column {col.name} on {table_obj.name}")

            ids = fetch_existing_ids(conn, ref_obj, fk.column.name, limit=5000)
            if not ids:
                if col.nullable:
                    row[col.name] = None
                    continue
                # no parent rows yet -> signal the caller
                raise RuntimeError(f"Referenced table '{ref_obj.name}' has no rows yet. Populate it first (it should appear earlier in the ordered list).")
            row[col.name] = random.choice(ids)
            continue

        # normal column -> generate value
        val = generate_value_for_column(col, conn=conn)
        # ensure non-nullable columns receive something sensible
        if val is None and not col.nullable:
            # if text column give empty string else 0
            ctype = str(col.type).lower()
            if "char" in ctype or "text" in ctype:
                val = ""
            elif "date" in ctype or "time" in ctype:
                val = fake.date_time_between(start_date='-3y', end_date='now')
            else:
                val = 0
        row[col.name] = val
    return row


def insert_rows_for_table(conn, table_obj, num_rows):
    print(f"Inserting {num_rows} rows into {table_obj.name} ...")
    rows = []
    for _ in range(num_rows):
        # build each row with awareness of FK columns (needs conn)
        rows.append(build_row(conn, table_obj))

    # Try bulk insert in a single transaction for this table
    try:
        with conn.begin():
            conn.execute(insert(table_obj), rows)
        print(f"✅ Bulk inserted {len(rows)} rows into {table_obj.name}")
        return
    except SQLAlchemyError as e:
        print(f"⚠️ Bulk insert failed for {table_obj.name}: {e}")
        # fall through to per-row retries (each in its own transaction) so we don't get a single aborted TXN

    # Per-row insert with separate transactions so a failed row doesn't kill the whole table
    inserted = 0
    for r in rows:
        try:
            with conn.begin():
                conn.execute(insert(table_obj).values(**r))
            inserted += 1
        except SQLAlchemyError as ex:
            print(f"❌ Row insert failed for {table_obj.name}: {ex}\nRow: {r}")
            # Continue with next rows (do not abort whole table)
            continue

    print(f"Inserted {inserted}/{len(rows)} rows into {table_obj.name} (after per-row retries).")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10, help="Number of rows to insert per dimension table")
    args = parser.parse_args()

    metadata.reflect(bind=engine)
    print("Reflected tables:", list(metadata.tables.keys()))

    # Ordered list (parents first) — edit if your actual names differ.
    ordered_dimensions = [
        "location_dimension", "cost_mapping_dimension", "license_details_dimension",
        "license_server_dimension", "dongle_details_dimension", "token_based_statistics_dimension",
        "host_details_dimension", "group_details_dimension", "utc_workinghours_dimension",
        "project_details_dimension", "process_details_dimension", "procured_license_cost_mapping_dimension",
        "user_details_dimension", "country_dimension"
    ]

    tables_to_run = []
    for name in ordered_dimensions:
        t = find_table_by_name(name)
        if t is not None:
            tables_to_run.append(t)
        else:
            print(f"⚠️ Warning: table '{name}' not found in DB; skipping it.")

    with engine.connect() as conn:
        for t in tables_to_run:
            try:
                insert_rows_for_table(conn, t, args.rows)
            except RuntimeError as rte:
                print(f"ERROR populating {t.name}: {rte}")
                print("Stop and fix ordering / missing parent data, or adjust ordered_dimensions.")
                return

    print("Done populating dimension tables.")


if __name__ == "__main__":
    main()
