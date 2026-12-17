from src.api import AeroAPI
from src.db_creator import create_database, create_tables
from src.db_manager import DBManager


def main() -> None:
    """Основная функция запуска приложения."""
    countries = [
        "Spain", "Germany", "France", "Italy", "Turkey",
        "United Kingdom", "Brazil", "Canada", "Japan", "India"
    ]

    create_database()
    create_tables()

    api = AeroAPI()
    db = DBManager()

    print("\nЗагрузка данных по странам и самолетам...")
    for country_name in countries:
        coords = api.get_country_coordinates(country_name)
        if coords:
            country_id = db.insert_country(coords)
            planes = api.get_aeroplanes_by_country(coords)
            db.insert_aeroplanes(planes, country_id)
            print(f"{country_name}: загружено {len(planes)} самолетов")

    print("\n--- Статистика из БД ---")
    print("1. Количество самолетов по странам:")
    for row in db.get_countries_and_aeroplanes_count():
        print(f"   {row[0]}: {row[1]}")

    print(f"\n2. Всего самолетов в базе: {len(db.get_all_aeroplanes())}")
    print(f"3. Средняя скорость: {db.get_avg_speed()} м/с")
    print(f"4. Самолетов со скоростью выше средней: {len(db.get_aeroplanes_with_higher_speed())}")

    keyword = input("\nВведите слово для поиска по позывному (например, RYR или AFR): ").strip()
    found = db.get_aeroplanes_with_keyword(keyword)
    print(f"5. Найдено самолетов по запросу '{keyword}': {len(found)}")
    for plane in found[:5]:
        print(f"   Страна: {plane[0]} | Позывной: {plane[1]} | Регистрация: {plane[2]} | Скорость: {plane[3]}")

    db.close()


if __name__ == "__main__":
    main()
