# Dummy Data Generation (NEW_DATA_PROJECT)

## Project Overview

**NEW_DATA_PROJECT** is a Python-based toolkit for generating high-quality, relationally-valid dummy data for a complex PostgreSQL database. The scripts automatically detect foreign key relationships and populate all tables with fake, but structurally sound, data using [Faker](https://faker.readthedocs.io/) and [SQLAlchemy](https://www.sqlalchemy.org/). This is ideal for development, testing, or training use.

Key features:
- **Table relationships always preserved:** Foreign keys always point to existing parents.
- **Automatic table population order:** Parent→child dependencies are respected, even for self-referential and cyclic tables.
- **Works with the real schema:** No hand-coded models; all logic is based on schema reflection from your existing PostgreSQL database.
- **Platform-agnostic scripts:** Main development on Windows with VS Code and standard PostgreSQL installations, but instructions are universal.

---

## Directory Structure & Content

| Item                         | Type     | Description                                                                                                     |
|------------------------------|----------|-----------------------------------------------------------------------------------------------------------------|
| `venv/`                      | folder   | Python virtual environment (all dependencies installed here; do NOT edit manually)                              |
| `config.py`                  | file     | Connection settings for your PostgreSQL database (DB_URL/engine, used by all scripts)                           |
| `connect_test_db1.py`        | file     | Quick script to test Python→PostgreSQL connectivity and print all tables; use to verify setup                   |
| `test_connection.py`         | file     | Legacy variant for basic connection testing                                                                     |
| `generate_additional_dummy.py`| file    | Populates "additional" tables (specified as per requirements) with fake data                                    |
| `generate_dimensions_dummy.py`| file    | Generates fake rows for all dimension tables, handling PK/FK and length constraints                             |
| `generate_facts_dummy.py`    | file     | Populates all fact tables, including correct foreign keys, referencing already existing dimension entries       |
| `generate_transactions_dummy.py`| file  | Populates all transaction tables with structurally valid, linked dummy data                                     |
| `overrides.py`               | file     | Provides custom rules for special-case columns (e.g., default group IDs, host names); used by main scripts      |
| `README.md`                  | file     | Project documentation (this file)                                                                               |
| (Other `.py` files)          | file     | Helper/test scripts for partial/step-wise populating, debugging, or specialized logic                           |

---

## How to Navigate the Project

1. **Open the project in VS Code**

   File → Open Folder → Select your project directory (e.g., `C:\Users\KOAN\new_data_project`).

2. **Activate the virtual environment**

   Open the integrated terminal and run:
   ```
   venv\Scripts\activate
   ```
   (For Unix/macOS: `source venv/bin/activate`)

---

## Configuration

- Edit `config.py` with your database credentials (user, password, dbname).
- All scripts import the engine from this file.

---

## Testing the Connection

To verify the Python→PostgreSQL connection, run:
```
python connect_test_db1.py
```
This should print a list of tables from your target DB, confirming a live connection.

---

## Populating Data

### Core dimension seeder (recommended first step):
```
python populate_core_dimensions.py --db-url "postgresql+psycopg2://user:password@localhost:5432/dbname" --rows 50
```
Replace `user`, `password`, and `dbname` as appropriate.

### Populate the full database (all tables, dependency-safe order):
```
python generate_dummy_full.py --db-url "postgresql+psycopg2://user:password@localhost:5432/dbname" --rows-dim 100 --rows-fact 500 --reset-seqs
```

### Specialized populators:
- `generate_dimensions_dummy.py` → Only dimension tables
- `generate_facts_dummy.py` → Only fact tables
- `generate_transactions_dummy.py` → Only transaction tables
- `generate_additional_dummy.py` → Only additional/project-specific tables

### Table-specific overrides:
Edit `overrides.py` for non-standard keys, ambiguous columns, or other custom logic.

---

## Verification

- Use [pgAdmin](https://www.pgadmin.org/) or another DB tool to visually check populated data and confirm that FK relationships are preserved.
- Sample SQL for checking table row count, orphans, etc., can be found in the scripts’ comments.

---

## Dependencies

- Python 3.8+
- PostgreSQL
- SQLAlchemy
- Faker
- psycopg2

Install all dependencies in your virtual environment:
```
pip install -r requirements.txt
```

---


## Acknowledgements

- [Faker](https://faker.readthedocs.io/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [psycopg2](https://www.psycopg.org/)

---

## Troubleshooting & Notes

- If you encounter errors related to DB connectivity, first check `config.py` and your Postgres server status.
- For cyclic/self-referential tables, the main script (`generate_dummy_full.py`) includes logic to preserve referential integrity.
- If your schema changes, simply rerun the scripts; reflection ensures the latest structure is used.


