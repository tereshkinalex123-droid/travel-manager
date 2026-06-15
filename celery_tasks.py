import asyncio
import os
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from celery_app import celery_app
from models import Task
from services.weather import fetch_weather
from crud import update_task_weather

DATABASE_URL = os.getenv("DATABASE_URL")

celery_engine = create_async_engine(
    DATABASE_URL,
    poolclass=NullPool,  #Disable connection caching for Celery
    echo=True
)
CelerySessionLocal = sessionmaker(celery_engine, class_=AsyncSession, expire_on_commit=False)


def run_async(coro):
    """
    Helper function to execute asynchronous coroutines
    inside Celery's synchronous thread worker.
    """
    try:
        return asyncio.run(coro)
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)


@celery_app.task
def refresh_all_tasks_weather():
    print("CELERY:   Starting periodic weather refresh...")
    run_async(async_refresh_all_tasks_weather())


async def async_refresh_all_tasks_weather():
    async with CelerySessionLocal() as db:
        result = await db.execute(select(Task).where(Task.is_completed == False))
        active_tasks = result.scalars().all()

        print(f"CELERY:   Found {len(active_tasks)} active tasks to update.")

        for task in active_tasks:
            weather_data = await fetch_weather(task.city)
            if weather_data:
                await update_task_weather(db, task.id, weather_data)
                print(f"CELERY:   Successfully updated weather cache for Task ID {task.id} ({task.city})")