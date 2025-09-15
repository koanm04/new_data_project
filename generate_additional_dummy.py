import argparse
import random
from datetime import datetime, timedelta
from sqlalchemy import (
    create_engine, Column, Integer, String, TIMESTAMP, BigInteger, Boolean, Float, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

# ---------------------- TABLE DEFINITIONS ---------------------- #

class OfficeTimeCalculation(Base):
    __tablename__ = "office_time_calculation"
    usage_id = Column(BigInteger, primary_key=True, autoincrement=True)
    duration_in_days = Column(Integer, nullable=True)
    user_id = Column(String(255), nullable=True)
    end_date_name = Column(String(50), nullable=True)
    if_startdate_weekend = Column(Boolean, nullable=True)
    if_enddate_weekend = Column(Boolean, nullable=True)
    shift_starttime = Column(String(10), nullable=True)
    shift_endtime = Column(String(10), nullable=True)
    shift_starttime_utc = Column(String(10), nullable=True)
    shift_endtime_utc = Column(String(10), nullable=True)
    avg_daily_working_hours = Column(Float, nullable=True)
    utilization_time = Column(Float, nullable=True)
    ts_ms = Column(TIMESTAMP, nullable=True)

class LicenseUsageDataRealtime(Base):
    __tablename__ = "license_usage_data_realtime"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(String(255), nullable=True)
    license_name = Column(String(255), nullable=True)
    timestamp = Column(TIMESTAMP, nullable=True)
    usage_duration = Column(Float, nullable=True)

class LicenseServerStatus(Base):
    __tablename__ = "license_server_status"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    server_name = Column(String(255), nullable=True)
    status = Column(String(50), nullable=True)
    checked_at = Column(TIMESTAMP, nullable=True)

class ProjectUsage(Base):
    __tablename__ = "project_usage"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_name = Column(String(255), nullable=True)
    user_id = Column(String(255), nullable=True)
    usage_hours = Column(Float, nullable=True)
    ts_ms = Column(TIMESTAMP, nullable=True)

class LicenseConcurrentMeasure(Base):
    __tablename__ = "license_concurrent_measure"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    license_name = Column(String(255), nullable=True)
    concurrent_users = Column(Integer, nullable=True)
    measured_at = Column(TIMESTAMP, nullable=True)

class LicenseServerHost(Base):
    __tablename__ = "license_server_host"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    server_host = Column(String(255), nullable=True)
    ip_address = Column(String(50), nullable=True)
    status = Column(String(50), nullable=True)

class LicenseQuantityTable(Base):
    __tablename__ = "license_quantity_table"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    license_name = Column(String(255), nullable=True)
    total_quantity = Column(Integer, nullable=True)
    allocated_quantity = Column(Integer, nullable=True)

class LicenseProcurementTable(Base):
    __tablename__ = "license_procurement_table"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    license_name = Column(String(255), nullable=True)
    procured_on = Column(TIMESTAMP, nullable=True)
    quantity = Column(Integer, nullable=True)


# ---------------------- DUMMY DATA GENERATORS ---------------------- #

def random_datetime():
    return datetime.now() - timedelta(days=random.randint(0, 365))


def populate_office_time_calculation(session, rows):
    for _ in range(rows):
        session.add(OfficeTimeCalculation(
            duration_in_days=random.randint(1, 30),
            user_id=f"user_{random.randint(1000, 9999)}",
            end_date_name=random.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]),
            if_startdate_weekend=random.choice([True, False]),
            if_enddate_weekend=random.choice([True, False]),
            shift_starttime=random.choice(["09:00", "10:00", "08:30"]),
            shift_endtime=random.choice(["17:00", "18:00", "16:30"]),
            shift_starttime_utc=random.choice(["03:30", "04:30", "02:30"]),
            shift_endtime_utc=random.choice(["11:30", "12:30", "10:30"]),
            avg_daily_working_hours=round(random.uniform(6.0, 9.0), 2),
            utilization_time=round(random.uniform(4.0, 8.0), 2),
            ts_ms=random_datetime()
        ))


def populate_license_usage_data_realtime(session, rows):
    for _ in range(rows):
        session.add(LicenseUsageDataRealtime(
            user_id=f"user_{random.randint(1000, 9999)}",
            license_name=f"License_{random.randint(1,20)}",
            timestamp=random_datetime(),
            usage_duration=round(random.uniform(0.5, 8.0), 2)
        ))


def populate_license_server_status(session, rows):
    for _ in range(rows):
        session.add(LicenseServerStatus(
            server_name=f"Server_{random.randint(1,10)}",
            status=random.choice(["UP", "DOWN"]),
            checked_at=random_datetime()
        ))


def populate_project_usage(session, rows):
    for _ in range(rows):
        session.add(ProjectUsage(
            project_name=f"Project_{random.randint(1,50)}",
            user_id=f"user_{random.randint(1000,9999)}",
            usage_hours=round(random.uniform(1, 12), 2),
            ts_ms=random_datetime()
        ))


def populate_license_concurrent_measure(session, rows):
    for _ in range(rows):
        session.add(LicenseConcurrentMeasure(
            license_name=f"License_{random.randint(1,20)}",
            concurrent_users=random.randint(1,50),
            measured_at=random_datetime()
        ))


def populate_license_server_host(session, rows):
    for _ in range(rows):
        session.add(LicenseServerHost(
            server_host=f"Host_{random.randint(1,20)}",
            ip_address=f"192.168.{random.randint(0,255)}.{random.randint(0,255)}",
            status=random.choice(["ACTIVE", "INACTIVE"])
        ))


def populate_license_quantity_table(session, rows):
    for _ in range(rows):
        total = random.randint(5, 50)
        allocated = random.randint(0, total)
        session.add(LicenseQuantityTable(
            license_name=f"License_{random.randint(1,20)}",
            total_quantity=total,
            allocated_quantity=allocated
        ))


def populate_license_procurement_table(session, rows):
    for _ in range(rows):
        session.add(LicenseProcurementTable(
            license_name=f"License_{random.randint(1,20)}",
            procured_on=random_datetime(),
            quantity=random.randint(1,50)
        ))


# ---------------------- MAIN SCRIPT ---------------------- #

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db_url", required=True, help="Database connection URL")
    parser.add_argument("--rows", type=int, default=10, help="Number of dummy rows per table")
    args = parser.parse_args()

    engine = create_engine(args.db_url)
    Base.metadata.create_all(engine)  # ensure all tables exist
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        populate_office_time_calculation(session, args.rows)
        populate_license_usage_data_realtime(session, args.rows)
        populate_license_server_status(session, args.rows)
        populate_project_usage(session, args.rows)
        populate_license_concurrent_measure(session, args.rows)
        populate_license_server_host(session, args.rows)
        populate_license_quantity_table(session, args.rows)
        populate_license_procurement_table(session, args.rows)

        session.commit()
        print(f"✅ Successfully inserted {args.rows} dummy rows into all tables.")

    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    main()
