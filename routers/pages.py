from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from crud import get_tasks
from auth import get_current_user

router = APIRouter(tags=["pages"])

templates = Jinja2Templates(directory="templates")

@router.get("/login")
async def get_login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth.html"
    )


@router.get("/tasks-page")
async def get_tasks_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    tasks = await get_tasks(db, current_user.id)
    return templates.TemplateResponse(
        request=request,
        name="tasks.html",
        context={"tasks": tasks, "user": current_user}
    )