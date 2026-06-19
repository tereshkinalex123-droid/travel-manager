# main.py
from contextlib import asynccontextmanager
import time
import logging
import jwt  # Import PyJWT
import redis.asyncio as aioredis
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status, Request
from fastapi.middleware.cors import CORSMiddleware

from routers import weather, tasks, auth, pages
from auth import security, config
from websocket_manager import ws_manager
from database import AsyncSessionLocal
from crud import get_user_by_username
from limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

api_logger = logging.getLogger("api_logger")
api_logger.setLevel(logging.INFO)
api_logger.propagate = False

if not api_logger.handlers:
    console_handler = logging.StreamHandler()
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(formatter)
    api_logger.addHandler(console_handler)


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

# @app.middleware("http")
# async def log_requests_middleware(request: Request, call_next):
#     start_time = time.perf_counter()
#
#     response = await call_next(request)
#
#     process_time = (time.perf_counter() - start_time) * 1000
#     client_ip = request.client.host if request.client else "unknown"
#
#     api_logger.info(
#         f"IP: {client_ip:15} | "
#         f"METHOD: {request.method:6} | "
#         f"PATH: {request.url.path:20} | "
#         f"STATUS: {response.status_code} | "
#         f"DURATION: {process_time:.2f}ms"
#     )
#
#     return response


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

app.include_router(pages.router)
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