# backend/schemas.py

from pydantic import BaseModel
from datetime import datetime

# --- User Schemas ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

    class Config:
        from_attributes = True

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

# --- CPU Schemas ---
class CPUMetricCreate(BaseModel):
    cpu_usage: float

class CPUMetric(BaseModel):
    id: int
    usage: float
    timestamp: datetime
    is_anomaly: bool

    class Config:
        from_attributes = True

# --- Memory Schemas ---
class MemoryMetricCreate(BaseModel):
    total: int
    available: int
    percent: float
    used: int

class MemoryMetric(BaseModel):
    id: int
    total: int
    available: int
    percent: float
    used: int
    timestamp: datetime
    is_anomaly: bool = False

    class Config:
        from_attributes = True

# --- Disk Schemas ---
class DiskMetricCreate(BaseModel):
    mountpoint: str
    total: int
    used: int
    free: int
    percent: float

class DiskMetric(BaseModel):
    id: int
    mountpoint: str
    total: int
    used: int
    free: int
    percent: float
    timestamp: datetime

    class Config:
        from_attributes = True

class LogEntryCreate(BaseModel):
    hostname: str
    message: str

class LogEntry(BaseModel):
    id: int
    timestamp: datetime
    hostname: str
    message: str

    class Config:
        from_attributes = True

class CommandRequest(BaseModel):
    command: str

class CommandResponse(BaseModel):
    command: str
    return_code: int
    output: str
    error: str

class SettingBase(BaseModel):
    value: str | None = None

class SettingCreate(SettingBase):
    key: str

class SettingUpdate(SettingBase):
    pass

class Setting(SettingBase):
    id: int
    key: str

    class Config:
        from_attributes = True