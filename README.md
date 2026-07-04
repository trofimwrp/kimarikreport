# Система учёта заявок

Backend на FastAPI + SQLite, фронт на React (BEM CSS).

## Быстрый старт

### 1. Backend

```bash
cd kimarik
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn api:app --reload --port 8000
```

Swagger / Postman: http://127.0.0.1:8000/docs

### 2. Frontend

```bash
cd kimarik/frontend
npm install
npm run dev
```

UI: http://127.0.0.1:5173

## Вход

| Логин   | Пароль     |
|---------|------------|
| manager | manager123 |

## API (ручки для Postman)

Все запросы кроме login требуют заголовок:

```
Authorization: Bearer <token>
```

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/health` | Проверка сервера |
| POST | `/api/auth/login` | Вход `{ "username", "password" }` |
| POST | `/api/auth/logout` | Выход |
| GET | `/api/meta/statuses` | Список статусов |
| GET | `/api/applications` | Все заявки |
| GET | `/api/applications?q=текст` | Поиск |
| GET | `/api/applications/{id}` | Одна заявка |
| POST | `/api/applications` | Создать заявку |
| PUT | `/api/applications/{id}` | Изменить данные |
| PATCH | `/api/applications/{id}/status` | Сменить статус `{ "status": "..." }` |

### Пример login (Postman)

```http
POST http://127.0.0.1:8000/api/auth/login
Content-Type: application/json

{
  "username": "manager",
  "password": "manager123"
}
```

Ответ:

```json
{
  "token": "...",
  "username": "manager"
}
```

### Пример создания заявки

```http
POST http://127.0.0.1:8000/api/applications
Authorization: Bearer <token>
Content-Type: application/json

{
  "client_name": "Иванов Иван",
  "phone": "+79001234567",
  "project": "Дом-120",
  "comment": "Нужна консультация"
}
```

## Структура

```
kimarik/
├── api.py              # REST API
├── database.py         # SQLite
├── auth.py
├── main.py             # старая консольная версия
├── frontend/           # React UI (BEM)
│   └── src/components/
│       ├── Login/
│       ├── Dashboard/
│       ├── ApplicationTable/
│       └── ApplicationForm/
└── ОТЧЕТ.md
```

## Консольная версия (опционально)

```bash
python3 main.py
```
