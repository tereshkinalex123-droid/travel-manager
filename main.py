from fastapi import FastAPI
from routers import weather, tasks, auth

app = FastAPI(title="Travel Task Manager")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(weather.router)
app.include_router(tasks.router)