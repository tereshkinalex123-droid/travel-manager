from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(
    key_func=get_remote_address, #identification users by IP
    storage_uri="redis://localhost:6379",
    default_limits=["100/minute"], #for one IP address
)