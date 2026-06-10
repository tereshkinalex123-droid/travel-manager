from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models import Task, User
from schemas import TaskCreate, TaskUpdate

#TASKS

async def create_task(db: AsyncSession, task: TaskCreate, user_id: int) -> Task:
    new_task = Task(
        title=task.title,
        description=task.description,
        city=task.city,
        is_completed=task.is_completed,
        user_id=user_id
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task

async def get_task(db: AsyncSession, task_id: int, user_id: int):
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    )
    return result.scalar_one_or_none()

async def get_tasks(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(Task)
        .where(Task.user_id == user_id)
        .offset(skip)
        .limit(limit)
        .order_by(Task.created_at.desc())
    )
    return result.scalars().all()

async def update_task(db: AsyncSession, task_id: int, user_id: int, task_update: TaskUpdate):
    update_data = task_update.model_dump(exclude_unset=True)
    if not update_data:
        return await get_task(db, task_id, user_id)
    stmt = (
        update(Task)
        .where(Task.id == task_id, Task.user_id == user_id)
        .values(**update_data)
        .returning(Task)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()

async def delete_task(db: AsyncSession, task_id: int, user_id: int):
    stmt = (
        delete(Task)
        .where(Task.id == task_id, Task.user_id == user_id)
    )
    await db.execute(stmt)
    await db.commit()

#USERS

async def get_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, username: str, hashed_password: str):
    db_user = User(username=username, hashed_password=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

#WEATHER

async def update_task_weather(db: AsyncSession, task_id: int, weather_data: dict) -> None:
    stmt = (
        update(Task)
        .where(Task.id == task_id)
        .values(weather_cache=weather_data)
    )
    await db.execute(stmt)
    await db.commit()