from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class WeatherResponse(BaseModel):
    city: str = Field(..., min_length=2, max_length=100, description="Название города")
    temperature: float = Field(..., description="Температура в градусах Цельсия")
    condition: str = Field(..., description="Описание погоды")

class TaskBase(BaseModel):
    title: str = Field(..., max_length=200, description="Название задачи")
    description: Optional[str] = Field(None, max_length=1000, description="Описание")
    city: str = Field(..., min_length=2, max_length=100, description="Город")
    is_completed: bool = Field(False, description="Выполнена ли задача")

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    city: Optional[str] = Field(None, min_length=2, max_length=100)
    is_completed: Optional[bool] = None

class TaskResponse(TaskBase):
    id: int
    weather_cache: Optional[dict] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True) # allows the Pydantic read object attributes when the data is not a default py dict

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=50)

class UserOut(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str