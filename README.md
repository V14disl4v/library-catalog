## Library Catalog API
  
### Architecture
api/ маршруты fastapi и схемы pydantic  
core/ конфигурация, подключение к бд и логирование  
data/ модель бд, уровень работы с бд через ORM  
domain/ маппер для ответа, уровень бизнес логики, исключения   
external/ отправляет запросы в Open Library и HTTP логика openlibrary   
### Tech stack
FastAPI 0.109+  
Uvicorn 0.27+  
PostgreSQL 16+  
SQLAlchemy 2.0+  
Alembic 1.13+  
Pydantic 2.5+  
httpx 0.26+  
Poetry Последняя версия  
### Getting started
Установить зависимости через `poetry install` и скопировать .env.example в .env.  
Запустить PostgreSQL через `docker compose up -d postgres`  
Применить миграции через `poetry run alembic upgrade head`  
Запустить API через `poetry run uvicorn src.library_catalog.main:app --reload` 
### API Documentation
Swagger UI: http://localhost:8000/docs  
ReDoc: http://localhost:8000/redoc


