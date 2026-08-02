TRAVEL TASK MANAGER
Асинхронное веб-приложение для планирования задач в путешествиях с интеграцией погодных данных в реальном времени.

СТЕК ТЕХНОЛОГИЙ:
Backend: Python, FastAPI, SQLAlchemy, Pydantic, Alembic
Database & Cache: PostgreSQL, Redis
Asynchronous Tasks: Celery, Celery Beat, Flower
Tools & Frontend: WebSockets, Jinja2 Templates, Bootstrap, Docker

ЧТО БЫЛО СДЕЛАНО:
1) Разработка архитектуры бэкенда:
  Спроектировал и разработал асинхронное веб-приложение на FastAPI c поддеркой WebSocket-соединения для мгновенного обновления.
  Настроил интеграцию с внешним API (WeatherAPI).
2) Работа с данными и миграции:
  Настроил асинхронное взаимодействие с СУБД PostgreSQL через SQLAlchemy.
  Реализовал автоматический запуск миграций с помощью Alembic.
3) Очереди задач и фоновые процессы:
  Реализовал фоновое обновление погодных данных и периодические задачи с помощью Celery + Redis.
4) Безопасность:
  Реализовал аутентификацию пользователей с использованием JWT-токенов и HttpOnly куки.
  Настроил динамический rate-limiting запросов с привязкой к ID пользователей для защиты API от перегрузок.
5) Деплой и развертывание:
  Полностью контейнеризировал стек из 6 связанных сервисов (FastAPI, Postgres, Redis, Celery Worker, Celery Beat, Flower) с помощью Docker и Docker Compose.
  Развернул приложение в продакшн на Linux-сервере.
