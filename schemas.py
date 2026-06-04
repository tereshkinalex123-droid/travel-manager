from pydantic import BaseModel, Field

class WeatherResponse(BaseModel):
    city: str = Field(..., min_length=2, max_length=100, description="Название города")
    temperature: float = Field(..., description="Температура в градусах Цельсия")
    condition: str = Field(..., description="Описание погоды")