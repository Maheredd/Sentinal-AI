from pydantic import BaseModel, Field
from typing import Optional, Literal

class NormalizedLog(BaseModel):
    timestamp: Optional[float] = None
    ip: str
    user: Optional[str] = "unknown"
    event: str
    endpoint: Optional[str] = None
    country: Optional[str] = None
    query_params: Optional[str] = ""
    payload: Optional[str] = ""
    body: Optional[str] = ""
    hour: Optional[int] = None
    day_of_week: Optional[int] = None
    success: Optional[bool] = None

class HealingToggleRequest(BaseModel):
    module: Literal["block_ip", "disable_user", "rate_limit"]
    enabled: bool

class LoginRequest(BaseModel):
    user: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)
