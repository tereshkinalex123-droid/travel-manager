import os
import httpx
from fastapi import FastAPI, HTTPException, Depends, status
from dotenv import load_dotenv
from schemas import WeatherResponse
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from crud import create_task, get_task, get_tasks, update_task, delete_task
from schemas import TaskCreate, TaskUpdate, TaskResponse
# from auth import get_current_user
# from models import User

load_dotenv()

app = FastAPI(title="Travel Task Manager")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/weather/{city}", response_model=WeatherResponse)
async def get_weather(city: str):
    api_key = os.getenv("WEATHERAPI_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="WeatherAPI key missing")

    url = "http://api.weatherapi.com/v1/current.json"
    params = {
        "key": api_key,
        "q": city
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="City not found or API error")

        data = response.json()
        return {
            "city": data["location"]["name"],
            "temperature": data["current"]["temp_c"],
            "condition": data["current"]["condition"]["text"]
        }

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
        task: TaskCreate,
        db: AsyncSession = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    # return await create_task(db, task, current_user.id)
    return await create_task(db, task, user_id=1)

@app.get("/tasks", response_model=list[TaskResponse])
async def list_tasks_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    # return await get_tasks(db, current_user.id, skip=skip, limit=limit)
    return await get_tasks(db, user_id=1, skip=skip, limit=limit)

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task_endpoint(
        task_id: int,
        db: AsyncSession = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    # task = await get_task(db, task_id, current_user.id)
    task = await get_task(db, task_id, user_id=1)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task_endpoint(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    # task = await update_task(db, task_id, current_user.id, task_update)
    task = await update_task(db, task_id, user_id=1, task_update=task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
        task_id: int,
        db: AsyncSession = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    # return await delete_task(db, task_id, current_user.id)
    await delete_task(db, task_id, user_id=1)
    return None