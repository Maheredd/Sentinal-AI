from pydantic import BaseModel
from typing import Optional

class NormalizedLog(BaseModel):
    timestamp: float
    ip: str
    user: Optional[str]
    event: str
    endpoint: Optional[str]
    country: Optional[str]
