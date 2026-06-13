import json
import httpx
from fastapi import APIRouter, HTTPException, Depends
from dotenv import load_dotenv
from schemas import WeatherResponse
from services.weather import fetch_weather
from redis.asyncio import Redis
from database import get_redis

load_dotenv()

router = APIRouter(prefix="/weather", tags=["weather"])

@router.get("/{city}", response_model=WeatherResponse)
async def get_weather(city: str, redis: Redis = Depends(get_redis)):
    cache_key = f"weather:{city.lower()}"
    cached_data = await redis.get(cache_key)

    if cached_data:
        print(f"INFO:     Redis cache HIT for city: '{city}'")
        data = json.loads(cached_data)
        return {
            "city": city,
            "temperature": data["temp_c"],
            "condition": data["condition"]
        }

    weather_data = await fetch_weather(city)

    if not weather_data:
        raise HTTPException(status_code=404, detail="City not found or API error")

    await redis.set(cache_key, json.dumps(weather_data), ex=600)

    return {
        "city": city,
        "temperature": weather_data["temp_c"],
        "condition": weather_data["condition"]
    }