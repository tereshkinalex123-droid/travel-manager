#main
from contextlib import asynccontextmanager

import jwt  # Import PyJWT (already installed in your environment)

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from routers import weather, tasks, auth
from auth import security, config

from websocket_manager import ws_manager
from database import AsyncSessionLocal
from crud import get_user_by_username

import redis.asyncio as aioredis

from limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.from_url(
        "redis://localhost:6379",
        encoding="utf8",
        decode_responses=True
    )
    yield

    await app.state.redis.close()

app = FastAPI(
    title="Travel Task Manager",
    lifespan=lifespan,
    swagger_ui_parameters={
        "persistAuthorization": True,
    }
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

security.handle_errors(app)


# main.py (Inside your websocket_endpoint function)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    headers = dict(websocket.headers)
    cookie_header = headers.get("cookie")
    token = None

    if cookie_header:
        cookies = {}
        for cookie in cookie_header.split(";"):
            if "=" in cookie:
                k, v = cookie.strip().split("=", 1)
                cookies[k] = v

        token = cookies.get("access_token_cookie")

    try:
        payload = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
    except Exception as e:
        print(f"WARNING:  WebSocket JWT decode failed: {e}")
        return

    async with AsyncSessionLocal() as db:
        user = await get_user_by_username(db, username)
        if not user:
            return
        user_id = user.id

    await ws_manager.connect(user_id, websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(user_id, websocket)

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