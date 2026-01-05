from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class StatusEnum(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PARTIAL = "PARTIAL"


class StatusBase(BaseModel):
    applicationName: str = Field(..., min_length=1, max_length=100)
    agentName: str = Field(..., min_length=1, max_length=150)
    documentType: str = Field(..., min_length=1, max_length=100)
    status: StatusEnum
    errorMessage: Optional[str] = None
    documentSizeBytes: Optional[int] = Field(None, ge=0)


class StatusOut(StatusBase):
    partitionKey: str
    rowKey: str
    updatedAt: datetime
