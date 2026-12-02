from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Any, Dict, Optional, List

class SensorVersionCreate(BaseModel):
    version: str

class SensorCreate(BaseModel):
    internal_id: str
    name: str
    version: str

class BirdCreate(BaseModel):
    bird_name: str

class SensorDataCreate(BaseModel):
    timestamp: datetime # ISO 8601 standart YYYY-MM-DDTHH:MM:SSZ
    is_light: bool
    latitude: float
    longitude: float
    internal_id: str
    
class SensorDataBatchEntry(BaseModel):
    timestamp: datetime
    is_light: bool
    latitude: float
    longitude: float
    
class SensorDataBatchCreate(BaseModel):
    internal_id: str
    entries: List[SensorDataBatchEntry] = Field(min_length=1, max_length=128)

class CoordinateResponse(BaseModel):
    latitude: float
    longitude: float
    timestamp: datetime




class CommandCreate(BaseModel):
    name: str
    description: Optional[str] = None
    params: Optional[str] = None

class CommandResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    params: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class CommandUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    params: Optional[str] = None


class CommandPriorityCreate(BaseModel):
    firmware_id: int
    command_id: int
    priority: int = 0

class CommandPriorityResponse(BaseModel):
    firmware_id: int
    command_id: int
    priority: int
    
    model_config = ConfigDict(from_attributes=True)




class CommandStatusCreate(BaseModel):
    sensor_id: int
    command_id: int
    firmware_id: int




# Для админки
class CommandStatusResponse(BaseModel):
    id: int
    sensor_id: int
    command_id: int
    firmware_id: int
    priority: int
    status: str
    created_at: datetime
    sent_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class CommandStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(pending|sent|done)$")
    priority: Optional[int] = None

class CommandExecutionResponse(BaseModel):
    id: int                   # ID записи в очереди
    command_id: int
    command_name: str
    command_params: Optional[str] = None
    priority: int
    firmware_id: int
    
    model_config = ConfigDict(from_attributes=True)