import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

load_dotenv()


def create_database() -> None:
    """Создает базу данных PostgreSQL, если она еще не существует."""
    db_name = os.getenv("DB_NAME", "sky_tracker")
    conn = psycopg2.connect(
        dbname="postgres",
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (db_name,))
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {db_name};")
        print(f"База данных {db_name} успешно создана.")
    else:
        print(f"База данных {db_name} уже существует.")

    cur.close()
    conn.close()


def create_tables() -> None:
    """Создает таблицы countries и aeroplanes в базе данных."""
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME", "sky_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS countries (
            country_id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            min_lat FLOAT NOT NULL,
            max_lat FLOAT NOT NULL,
            min_lon FLOAT NOT NULL,
            max_lon FLOAT NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS aeroplanes (
            aeroplane_id SERIAL PRIMARY KEY,
            icao24 VARCHAR(20) NOT NULL,
            callsign VARCHAR(50),
            origin_country VARCHAR(100),
            velocity FLOAT,
            country_id INT REFERENCES countries(country_id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("Таблицы countries и aeroplanes успешно созданы.")
