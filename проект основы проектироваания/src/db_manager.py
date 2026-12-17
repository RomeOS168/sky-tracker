import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DBManager:
    """Класс для управления данными в базе данных PostgreSQL."""

    def __init__(self) -> None:
        self.conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME", "sky_tracker"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )
        self.conn.autocommit = True

    def insert_country(self, country_data: dict) -> int:
        """Добавляет страну в таблицу countries и возвращает её country_id."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO countries (name, min_lat, max_lat, min_lon, max_lon)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (name) DO UPDATE SET
                    min_lat = EXCLUDED.min_lat,
                    max_lat = EXCLUDED.max_lat,
                    min_lon = EXCLUDED.min_lon,
                    max_lon = EXCLUDED.max_lon
                RETURNING country_id;
                """,
                (
                    country_data["name"],
                    country_data["min_lat"],
                    country_data["max_lat"],
                    country_data["min_lon"],
                    country_data["max_lon"],
                ),
            )
            return cur.fetchone()[0]

    def insert_aeroplanes(self, aeroplanes: list[dict], country_id: int) -> None:
        """Добавляет список самолетов в таблицу aeroplanes для указанной страны."""
        with self.conn.cursor() as cur:
            for plane in aeroplanes:
                cur.execute(
                    """
                    INSERT INTO aeroplanes (icao24, callsign, origin_country, velocity, country_id)
                    VALUES (%s, %s, %s, %s, %s);
                    """,
                    (
                        plane["icao24"],
                        plane["callsign"],
                        plane["origin_country"],
                        plane["velocity"],
                        country_id,
                    ),
                )

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """Получает список всех стран и количество самолетов в каждой стране."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, COUNT(a.aeroplane_id)
                FROM countries c
                LEFT JOIN aeroplanes a ON c.country_id = a.country_id
                GROUP BY c.name
                ORDER BY COUNT(a.aeroplane_id) DESC;
            """)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple]:
        """Получает список всех самолетов с указанием страны их нахождения."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, a.callsign, a.origin_country, a.velocity
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.country_id;
            """)
            return cur.fetchall()

    def get_avg_speed(self) -> float:
        """Получает среднюю скорость всех самолетов в базе данных."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT AVG(velocity) FROM aeroplanes;")
            result = cur.fetchone()[0]
            return round(float(result), 2) if result else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """Получает список всех самолетов, у которых скорость выше средней."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, a.callsign, a.origin_country, a.velocity
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.country_id
                WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes);
            """)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """Получает список самолетов, в позывном которых есть ключевое слово."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.name, a.callsign, a.origin_country, a.velocity
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.country_id
                WHERE a.callsign ILIKE %s;
                """,
                (f"%{keyword}%",),
            )
            return cur.fetchall()

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self.conn.close()
