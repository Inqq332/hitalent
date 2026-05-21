# Department Management API

API для управления структурой подразделений и сотрудниками. Реализовано на Django REST Framework с использованием PostgreSQL и Docker.

## Основные возможности

- Иерархическая структура подразделений (дерево).
- Управление сотрудниками внутри подразделений.
- Гибкое получение данных с настройкой глубины вложенности подразделений.
- Удаление подразделений в двух режимах: каскадное и с переназначением сотрудников.
- Автоматическая документация OpenAPI (Swagger/Redoc).
- Тестирование с помощью pytest.

## Технологии

- Python 3.14
- Django 5.x
- Django REST Framework
- PostgreSQL 15
- Docker & Docker Compose
- pytest
- drf-spectacular (OpenAPI 3.0)

## Запуск проекта

### С использованием Docker (рекомендуется)

1. Убедитесь, что у вас установлены [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/).
2. Соберите и запустите контейнеры:
   ```bash
   docker-compose up --build
   ```
3. После запуска API будет доступно по адресу: `http://localhost:8000/api/`

### Локальный запуск (без Docker)

1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Настройте базу данных PostgreSQL и создайте файл `.env` в корне проекта (см. параметры в `settings.py`).
3. Примените миграции:
   ```bash
   python manage.py migrate
   ```
4. Запустите сервер:
   ```bash
   python manage.py runserver
   ```

## Документация API

После запуска проекта документация доступна в форматах:

- **Swagger UI**: [http://localhost:8000/api/docs/swagger/](http://localhost:8000/api/docs/swagger/)
- **Redoc**: [http://localhost:8000/api/docs/redoc/](http://localhost:8000/api/docs/redoc/)
- **Schema (YAML)**: [http://localhost:8000/api/schema/](http://localhost:8000/api/schema/)

## Основные эндпоинты

- `POST /api/departments/` — Создать подразделение.
- `GET /api/departments/{id}/` — Получить детали подразделения.
  - Параметры запроса: `depth` (1-5), `include_employees` (true/false).
- `PATCH /api/departments/{id}/` — Изменить подразделение (в т.ч. переместить в дереве).
- `DELETE /api/departments/{id}/` — Удалить подразделение.
  - Параметры запроса: `mode` (cascade/reassign), `reassign_to_department_id` (для reassign).
- `POST /api/departments/{id}/employees/` — Создать сотрудника в подразделении.

## Тестирование

Запуск тестов внутри контейнера:
```bash
docker-compose exec web pytest
```
Или локально:
```bash
pytest
```
