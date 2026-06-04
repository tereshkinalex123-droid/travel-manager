import os
import httpx
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from schemas import WeatherResponse

load_dotenv()

app = FastAPI(title="Travel Task Manager")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/weather/{city}", response_model=WeatherResponse)
async def get_weather(city: str):
    api_key = os.getenv("WEATHERAPI_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="WeatherAPI key missing")

    url = "http://api.weatherapi.com/v1/current.json"
    params = {
        "key": api_key,
        "q": city
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="City not found or API error")

        data = response.json()
        return {
            "city": data["location"]["name"],
            "temperature": data["current"]["temp_c"],
            "condition": data["current"]["condition"]["text"]
        }