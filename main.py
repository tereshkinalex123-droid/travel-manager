#main
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import weather, tasks, auth
from auth import security

app = FastAPI(
    title="Travel Task Manager",
    swagger_ui_parameters={
        "persistAuthorization": True,
    }
)

security.handle_errors(app)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(weather.router)
app.include_router(tasks.router)

# main.py
origins = [
    "http://localhost:5500",   # VS Code
    "http://127.0.0.1:5500",
    "http://localhost:63342",  # PyCharm (Обязательно добавьте эту строку)
    "http://127.0.0.1:63342",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  # Разрешает браузеру отправлять и сохранять HttpOnly куки
    allow_methods=["*"],     # Разрешает все типы запросов (GET, POST, PUT, DELETE, OPTIONS)
    allow_headers=["*"],     # Разрешает любые заголовки (включая X-CSRF-Token)
)