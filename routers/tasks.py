from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db, AsyncSessionLocal
from crud import create_task, get_task, get_tasks, update_task, delete_task, update_task_weather
from schemas import TaskCreate, TaskUpdate, TaskResponse
from auth import get_current_user
from services.weather import fetch_weather

from sqlalchemy import select
from models import User, Task
from websocket_manager import ws_manager

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
)

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
        task: TaskCreate,
        background_tasks: BackgroundTasks,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    new_task = await create_task(db, task, current_user.id)

    background_tasks.add_task(update_task_weather_bg, new_task.id, new_task.city)

    return new_task

@router.get("/", response_model=list[TaskResponse])
async def list_tasks_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await get_tasks(db, current_user.id, skip=skip, limit=limit)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_endpoint(
        task_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    task = await get_task(db, task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task_endpoint(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = await update_task(db, task_id, current_user.id, task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
        task_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    await delete_task(db, task_id, current_user.id)
    return None

async def update_task_weather_bg(task_id: int, city: str):
    weather_data = await fetch_weather(city)
    if weather_data:
        async with AsyncSessionLocal() as db:

            await update_task_weather(db, task_id, weather_data)

            result = await db.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one_or_none()

            if task:
                await ws_manager.send_personal_message(
                    {
                        "type": "weather_update",
                        "task_id": task.id,
                        "weather_cache": task.weather_cache
                    },
                    user_id=task.user_id
                )