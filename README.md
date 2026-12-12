## Запуск проекта

Требования: Python 3.11+.
Проект проверен на Python 3.12.7.

Создание виртуального окружения:

```bash
python -m venv .venv
```

Активация на Windows:

```cmd
.venv\Scripts\activate
```

Активация на Linux/macOS:

```bash
source .venv/bin/activate
```

Установка зависимостей:

```bash
python -m pip install -r requirements.txt
```

Запуск приложения:

```bash
python -m uvicorn app.main:app --reload
```

База данных и тарифы создаются автоматически при запуске.

Swagger UI: http://127.0.0.1:8000/docs

## Запуск тестов

```bash
python -m pytest -v
```

Результат: 6 passed.

## Примеры запросов

### Получение списка тарифов

GET /plans

### Регистрация клиента

POST /clients

```json
{
    "name": "Максим",
    "phone": "79991234567"
}
```

### Покупка абонемента

POST /clients/1/memberships

```json
{
    "plan_id": 2
}
```

### Регистрация посещения

POST /clients/1/visits

## ER-диаграмма базы данных

![ER-диаграмма](docs/er-diagram.jpeg)

## Дополнительная документация

[Архитектура и реализация](docs/implementation.md)
