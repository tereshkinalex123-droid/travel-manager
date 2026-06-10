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

origins = [
    "http://localhost:63342",
    "http://127.0.0.1:63342",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)