#auth
from authx import AuthX, AuthXConfig, TokenPayload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status
from fastapi import Request
from database import get_db
from crud import get_user_by_username
import bcrypt

config = AuthXConfig(
    JWT_SECRET_KEY="your-secret-key",
    JWT_TOKEN_LOCATION=["cookies"],
    JWT_COOKIE_CSRF_PROTECT=True,
    JWT_COOKIE_SECURE=False,
    JWT_COOKIE_SAMESITE="lax",

)
security = AuthX(config=config)

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed.encode("utf-8"),
    )


# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# 1. Объявляем схему. Она вернет кнопку Authorize и заставит Swagger отправлять заголовок
# security_scheme = HTTPBearer()


async def get_current_user(
        request: Request,
        payload: TokenPayload = Depends(security.access_token_required),
        db: AsyncSession = Depends(get_db)
):
    username = payload.sub
    print()
    for name, value in request.cookies.items():
        print(f"{name}: {value}")
    print()
    print(username)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await get_user_by_username(db, username)
    print(user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user