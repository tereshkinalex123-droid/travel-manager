import os
import httpx
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
from schemas import WeatherResponse
from services.weather import fetch_weather

load_dotenv()

router = APIRouter(prefix="/weather", tags=["weather"])

@router.get("/{city}", response_model=WeatherResponse)
async def get_weather(city: str):
    data = await fetch_weather(city)

    return {
        "city": city,
        "temperature": data["temperature"],
        "condition": data["condition"]
    }