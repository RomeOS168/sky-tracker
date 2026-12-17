\# Sky Tracker — Мониторинг авиатрафика с сохранением в PostgreSQL



Проект получает географические границы стран через Nominatim API, собирает актуальные данные о воздушных судах в воздушном пространстве этих стран через OpenSky Network API и сохраняет информацию в реляционную базу данных PostgreSQL.



\## Структура проекта

\- `src/api.py` — класс `AeroAPI` для работы с внешними API.

\- `src/db\_creator.py` — функции для создания базы данных и таблиц (`countries`, `aeroplanes`).

\- `src/db\_manager.py` — класс `DBManager` для выполнения SQL-запросов и аналитики.

\- `main.py` — точка входа, запускающая сбор данных и демонстрацию работы методов БД.

\- `requirements.txt` — список зависимостей проекта.



\## Установка и запуск

1\. Установите зависимости:

&#x20;  ```bash

&#x20;  pip install -r requirements.txt

&#x20;  ```

2\. Создайте файл `.env` в корне проекта (по примеру `.env.example`) и укажите параметры подключения к PostgreSQL:

&#x20;  ```env

&#x20;  DB\_NAME=sky\_tracker

&#x20;  DB\_USER=postgres

&#x20;  DB\_PASSWORD=your\_password

&#x20;  DB\_HOST=localhost

&#x20;  DB\_PORT=5432

&#x20;  ```

3\. Запустите проект:

&#x20;  ```bash

&#x20;  python main.py

&#x20;  ```



